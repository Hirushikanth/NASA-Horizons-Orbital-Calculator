#!/usr/bin/env python3
"""
NASA Horizons Orbital Calculator

Fetches high-precision orbital data from NASA's Horizons API and calculates
orbital speed, position, and orbital elements with extended precision (float128).

Documentation: https://ssd-api.jpl.nasa.gov/doc/horizons.html
"""

import requests
import json
import re
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import sys

# Try to use float128 for extended precision, fallback to float64
try:
    import numpy as np
    float_type = np.float128
    HAS_FLOAT128 = True
except (ImportError, AttributeError, TypeError):
    # float128 not available on all platforms
    float_type = float
    HAS_FLOAT128 = False
    np = None

# Physical constants (with high precision)
CONST_AU_KM = 149597870.700  # 1 AU in km
CONST_C = 299792.458  # Speed of light in km/s
CONST_GM_SUN = 132712440041.939400  # GM of Sun in km^3/s^2 (DE441 origin)
CONST_SECONDS_PER_DAY = 86400.0

# Horizons API endpoint
HORIZONS_API_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"

# Standard Horizons body IDs
BODY_IDS = {
    'sun': '10',
    'mercury': '199',
    'venus': '299',
    'earth': '399',
    'mars': '499',
    'jupiter': '599',
    'saturn': '699',
    'uranus': '799',
    'neptune': '899',
    'pluto': '999',
    'moon': '301',
}

# Center codes mapping (for CENTER parameter)
CENTER_CODES = {
    'sun': '@10',  # Sun center
    'mercury': '@199',
    'venus': '@299',
    'earth': '@399',  # Geocentric
    'mars': '@499',
    'jupiter': '@599',
    'saturn': '@699',
    'uranus': '@799',
    'neptune': '@899',
    'pluto': '@999',
    'moon': '@301',
    'geo': '500@399',  # Geocentric observer at Earth
}


@dataclass
class OrbitalData:
    """Container for orbital state and derived quantities."""
    jd: float  # Julian Day
    date_str: str  # Date string from API
    x: float  # km
    y: float  # km
    z: float  # km
    vx: float  # km/s
    vy: float  # km/s
    vz: float  # km/s
    
    # Derived quantities
    distance: Optional[float] = None  # Distance from center (km)
    orbital_speed: Optional[float] = None  # ||v|| (km/s)
    semi_major_axis: Optional[float] = None  # km
    eccentricity: Optional[float] = None
    inclination: Optional[float] = None  # degrees
    raan: Optional[float] = None  # Right Ascension of Ascending Node (degrees)
    arg_of_perigee: Optional[float] = None  # degrees
    true_anomaly: Optional[float] = None  # degrees
    mean_anomaly: Optional[float] = None  # degrees


class HorizonsCalculator:
    """Interface to NASA Horizons API for orbital calculations."""
    
    def __init__(self, target: str = "499", center: str = "earth", 
                 ref_frame: str = "ICRF", precision_mode: str = "auto"):
        """
        Initialize the Horizons calculator.
        
        Args:
            target: Horizons target body ID or name (default: Mars/499)
            center: Horizons center body name or code (default: earth)
            ref_frame: Reference frame (ICRF or B1950, default: ICRF)
            precision_mode: "auto", "float64", or "float128" (default: auto)
        """
        self.target = self._resolve_body(target)
        self.center = self._resolve_center(center)
        self.ref_frame = ref_frame
        self.api_version = None
        self.target_name = None
        self.center_name = None
        
        # Set precision mode
        if precision_mode == "float128" and not HAS_FLOAT128:
            print("Warning: float128 not available on this platform, using float64")
            self.use_float128 = False
        elif precision_mode == "float64":
            self.use_float128 = False
        else:  # auto
            self.use_float128 = HAS_FLOAT128
        
        if self.use_float128:
            print("Using extended precision (float128)")
        else:
            print("Using standard precision (float64)")
    
    def _resolve_body(self, body: str) -> str:
        """Resolve body name to Horizons ID if needed."""
        body_lower = body.lower().strip()
        if body_lower in BODY_IDS:
            return BODY_IDS[body_lower]
        return body
    
    def _resolve_center(self, center: str) -> str:
        """Resolve center name to Horizons center code if needed."""
        center_lower = center.lower().strip()
        if center_lower in CENTER_CODES:
            return CENTER_CODES[center_lower]
        # If it starts with '@' or contains '@', use as-is
        if '@' in center:
            return center
        # Otherwise treat as a body ID and convert
        if center_lower in BODY_IDS:
            return '@' + BODY_IDS[center_lower]
        return center
    
    def _build_url(self, start_time: str, stop_time: str, step_size: str = "1 d",
                   ephem_type: str = "VECTORS", vec_table: int = 2) -> str:
        """
        Build Horizons API URL with proper URL encoding.
        
        Args:
            start_time: Start time (e.g., "2006-01-01")
            stop_time: Stop time (e.g., "2006-01-20")
            step_size: Step size (e.g., "1 d", "1 h", "10 m")
            ephem_type: VECTORS, ELEMENTS, or OBSERVER
            vec_table: Vector table format (1-6), default 2 (position + velocity)
        
        Returns:
            Complete API URL with proper encoding
        """
        params = {
            'format': 'text',
            'COMMAND': f"'{self.target}'",
            'OBJ_DATA': 'YES',
            'MAKE_EPHEM': 'YES',
            'EPHEM_TYPE': ephem_type,
            'CENTER': self.center,
            'START_TIME': f"'{start_time}'",
            'STOP_TIME': f"'{stop_time}'",
            'STEP_SIZE': f"'{step_size}'",
            'REF_SYSTEM': self.ref_frame,
            'OUT_UNITS': 'KM-S',
            'VEC_TABLE': str(vec_table),
            'VEC_CORR': 'NONE',  # Geometric states (no light-time correction)
        }
        
        # Build URL with proper encoding
        query_parts = []
        for key, value in params.items():
            # URL encode the value: spaces -> %20, quotes remain for clarity in this context
            value_encoded = value.replace(' ', '%20')
            query_parts.append(f"{key}={value_encoded}")
        
        return HORIZONS_API_URL + "?" + "&".join(query_parts)
    
    def fetch_ephemeris(self, start_time: str, stop_time: str, 
                       step_size: str = "1 d", ephem_type: str = "VECTORS") -> str:
        """
        Fetch raw ephemeris data from Horizons API.
        
        Args:
            start_time: Start time
            stop_time: Stop time
            step_size: Step size
            ephem_type: Ephemeris type
        
        Returns:
            Raw text response from API
        
        Raises:
            requests.RequestException: If API call fails
        """
        url = self._build_url(start_time, stop_time, step_size, ephem_type)
        
        print(f"Fetching ephemeris from Horizons API...")
        print(f"Target: {self.target}, Center: {self.center}")
        print(f"Time range: {start_time} to {stop_time}")
        print(f"Ephemeris type: {ephem_type}")
        
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.exceptions.Timeout:
            raise RuntimeError("API request timed out (>30s)")
        except requests.exceptions.ConnectionError as e:
            raise RuntimeError(f"Failed to connect to Horizons API: {e}")
        except requests.exceptions.HTTPError as e:
            raise RuntimeError(f"HTTP error {response.status_code}: {response.text[:200]}")
    
    def parse_response(self, response_text: str) -> Tuple[Dict, List[OrbitalData]]:
        """
        Parse Horizons API text response.
        
        Args:
            response_text: Raw text response from API
        
        Returns:
            Tuple of (header_dict, list_of_orbital_data)
        """
        lines = response_text.split('\n')
        
        # Parse header
        header = {}
        header['api_version'] = self._extract_header_value(lines, "API VERSION")
        header['api_source'] = self._extract_header_value(lines, "API SOURCE")
        header['target_name'] = self._extract_header_value(lines, "Target body name")
        header['center_name'] = self._extract_header_value(lines, "Center body name")
        header['center_site'] = self._extract_header_value(lines, "Center-site name")
        header['start_time'] = self._extract_header_value(lines, "Start time")
        header['stop_time'] = self._extract_header_value(lines, "Stop  time")
        header['step_size'] = self._extract_header_value(lines, "Step-size")
        
        self.api_version = header['api_version']
        self.target_name = header['target_name']
        self.center_name = header['center_name']
        
        # Find data table markers
        soe_idx = self._find_line_index(lines, "$$SOE")
        eoe_idx = self._find_line_index(lines, "$$EOE")
        
        if soe_idx is None or eoe_idx is None:
            raise ValueError("Could not find data markers ($$SOE, $$EOE) in response")
        
        # Parse data lines (multi-line format: JD line, position line, velocity line)
        orbital_data = []
        i = soe_idx + 1
        while i < eoe_idx:
            line = lines[i].strip()
            if line and not line.startswith('$$'):
                try:
                    # This should be a JD line
                    jd, date_str = self._parse_jd_line(line)
                    
                    # Next line should be position (X, Y, Z)
                    i += 1
                    if i >= eoe_idx:
                        break
                    x, y, z = self._parse_position_line(lines[i].strip())
                    
                    # Next line should be velocity (VX, VY, VZ)
                    i += 1
                    if i >= eoe_idx:
                        break
                    vx, vy, vz = self._parse_velocity_line(lines[i].strip())
                    
                    data = OrbitalData(
                        jd=jd,
                        date_str=date_str,
                        x=x, y=y, z=z,
                        vx=vx, vy=vy, vz=vz
                    )
                    orbital_data.append(data)
                except Exception as e:
                    pass  # Skip lines that don't parse
            i += 1
        
        return header, orbital_data
    
    def _extract_header_value(self, lines: List[str], key: str) -> Optional[str]:
        """Extract a value from header using key prefix."""
        for line in lines:
            if key in line:
                # Split by colon or equals, take the part after
                if ':' in line:
                    return line.split(':', 1)[1].strip()
                elif '=' in line:
                    return line.split('=', 1)[1].strip()
        return None
    
    def _find_line_index(self, lines: List[str], marker: str) -> Optional[int]:
        """Find the index of a line containing a marker."""
        for i, line in enumerate(lines):
            if marker in line:
                return i
        return None
    
    def _parse_jd_line(self, line: str) -> Tuple[float_type, str]:
        """
        Parse JD line: "2453736.500000000 = A.D. 2006-Jan-01 00:00:00.0000 TDB"
        Returns: (jd, date_string)
        """
        # Example: "2453736.500000000 = A.D. 2006-Jan-01 00:00:00.0000 TDB"
        parts = line.split('=')
        if len(parts) < 2:
            raise ValueError(f"Could not parse JD line: {line}")
        
        jd = float_type(parts[0].strip())
        date_part = parts[1].strip()
        
        # Extract the A.D. date part
        if 'A.D.' in date_part:
            date_part = date_part.replace('A.D.', '').strip()
            # Remove TDB and everything after
            if 'TDB' in date_part:
                date_part = date_part.split('TDB')[0].strip()
            elif 'UT' in date_part:
                date_part = date_part.split('UT')[0].strip()
        
        return jd, date_part
    
    def _parse_position_line(self, line: str) -> Tuple[float_type, float_type, float_type]:
        """
        Parse position line: " X = 8.749529336825952E+07 Y = 7.604048138846333E+07 Z = 3.126488427759476E+06"
        Returns: (x, y, z)
        """
        # Remove leading/trailing whitespace and split by X, Y, Z markers
        x = self._extract_value_after(line, 'X')
        y = self._extract_value_after(line, 'Y')
        z = self._extract_value_after(line, 'Z')
        
        return float_type(x), float_type(y), float_type(z)
    
    def _parse_velocity_line(self, line: str) -> Tuple[float_type, float_type, float_type]:
        """
        Parse velocity line: " VX= 7.367178836598974E+00 VY= 1.398625134300656E+01 VZ= 7.299094509021016E-01"
        Returns: (vx, vy, vz)
        """
        vx = self._extract_value_after(line, 'VX')
        vy = self._extract_value_after(line, 'VY')
        vz = self._extract_value_after(line, 'VZ')
        
        return float_type(vx), float_type(vy), float_type(vz)
    
    def _extract_value_after(self, line: str, key: str) -> float:
        """
        Extract numeric value that appears after 'key=' or 'key ' in a line.
        Example: " X = 8.749E+07" or "VX= 7.367E+00"
        """
        # Find the key
        idx = line.find(key)
        if idx == -1:
            raise ValueError(f"Key '{key}' not found in line: {line}")
        
        # Move past the key and '=' signs
        idx += len(key)
        while idx < len(line) and line[idx] in '= \t':
            idx += 1
        
        # Extract the number (handle scientific notation)
        start = idx
        while idx < len(line) and line[idx] not in ' \tYZ':
            idx += 1
        
        value_str = line[start:idx].strip()
        return float(value_str)
    
    def _parse_data_line(self, line: str) -> Optional[OrbitalData]:
        """
        Parse a single ephemeris data line (old single-line format).
        This is deprecated in favor of multi-line parsing.
        """
        return None
    
    def calculate_derived_quantities(self, data: List[OrbitalData], 
                                     mu: Optional[float] = None) -> List[OrbitalData]:
        """
        Calculate derived orbital quantities from state vectors.
        
        Args:
            data: List of OrbitalData with position and velocity
            mu: Gravitational parameter (GM) in km^3/s^2. Default is Sun's GM.
        
        Returns:
            List of OrbitalData with calculated quantities filled in
        """
        if mu is None:
            mu = CONST_GM_SUN
        
        if HAS_FLOAT128 and self.use_float128:
            mu = np.float128(mu)
        else:
            mu = float_type(mu)
        
        for point in data:
            # Position and velocity as tuples of float_type
            if HAS_FLOAT128 and self.use_float128:
                r = np.array([float(point.x), float(point.y), float(point.z)], dtype=np.float128)
                v = np.array([float(point.vx), float(point.vy), float(point.vz)], dtype=np.float128)
            else:
                r = (float_type(point.x), float_type(point.y), float_type(point.z))
                v = (float_type(point.vx), float_type(point.vy), float_type(point.vz))
            
            # Distance from center
            distance = float(self._magnitude(r))
            point.distance = distance
            
            # Orbital speed (velocity magnitude)
            speed = float(self._magnitude(v))
            point.orbital_speed = speed
            
            # Orbital elements from state vectors
            try:
                a, e, i, raan, w, nu, M = self._compute_orbital_elements(
                    r, v, mu
                )
                point.semi_major_axis = float(a)
                point.eccentricity = float(e)
                point.inclination = float(i)
                point.raan = float(raan)
                point.arg_of_perigee = float(w)
                point.true_anomaly = float(nu)
                point.mean_anomaly = float(M)
            except Exception as e:
                pass  # Skip orbital element computation on error
        
        return data
    
    def _magnitude(self, vec):
        """Compute magnitude of 3D vector."""
        if HAS_FLOAT128 and isinstance(vec, np.ndarray):
            return np.linalg.norm(vec)
        else:
            return (vec[0]**2 + vec[1]**2 + vec[2]**2) ** 0.5
    
    def _dot(self, v1, v2):
        """Dot product of two 3D vectors."""
        if HAS_FLOAT128 and isinstance(v1, np.ndarray):
            return np.dot(v1, v2)
        else:
            return v1[0]*v2[0] + v1[1]*v2[1] + v1[2]*v2[2]
    
    def _cross(self, v1, v2):
        """Cross product of two 3D vectors."""
        if HAS_FLOAT128 and isinstance(v1, np.ndarray):
            return np.cross(v1, v2)
        else:
            return (
                v1[1]*v2[2] - v1[2]*v2[1],
                v1[2]*v2[0] - v1[0]*v2[2],
                v1[0]*v2[1] - v1[1]*v2[0]
            )
    
    def _compute_orbital_elements(self, r, v, mu) -> Tuple:
        """
        Compute osculating orbital elements from position and velocity vectors.
        
        Args:
            r: Position vector [x, y, z] in km (array or tuple)
            v: Velocity vector [vx, vy, vz] in km/s (array or tuple)
            mu: Gravitational parameter (GM) in km^3/s^2
        
        Returns:
            Tuple of (a, e, i, Omega, w, nu, M) where:
            - a: semi-major axis (km)
            - e: eccentricity
            - i: inclination (degrees)
            - Omega: right ascension of ascending node (degrees)
            - w: argument of perigee (degrees)
            - nu: true anomaly (degrees)
            - M: mean anomaly (degrees)
        """
        import math
        
        # Specific orbital energy
        r_mag = self._magnitude(r)
        v_mag = self._magnitude(v)
        epsilon = v_mag**2 / 2.0 - float(mu) / r_mag
        
        # Semi-major axis
        a = -float(mu) / (2.0 * epsilon)
        
        # Angular momentum vector
        h = self._cross(r, v)
        h_mag = self._magnitude(h)
        
        # Inclination
        if HAS_FLOAT128 and isinstance(h, np.ndarray):
            h_z = float(h[2])
        else:
            h_z = float(h[2])
        i_rad = self._acos_safe(h_z / h_mag)
        i_deg = self._rad_to_deg(i_rad)
        
        # Eccentricity vector and magnitude
        e_vec = self._compute_eccentricity_vector(r, v, h, mu)
        e = self._magnitude(e_vec)
        
        # Right ascination of ascending node (Omega)
        n = self._compute_ascending_node(h)
        n_mag = self._magnitude(n)
        
        if n_mag > 1e-10:
            if HAS_FLOAT128 and isinstance(n, np.ndarray):
                cos_Omega = float(n[0] / n_mag)
                sin_Omega = float(n[1] / n_mag)
            else:
                cos_Omega = float(n[0] / n_mag)
                sin_Omega = float(n[1] / n_mag)
            Omega_rad = self._atan2_safe(sin_Omega, cos_Omega)
        else:
            Omega_rad = 0.0  # i ≈ 0, Omega undefined
        
        Omega_deg = self._rad_to_deg(Omega_rad)
        
        # Argument of perigee (omega)
        if n_mag > 1e-10:
            numerator = self._dot(n, e_vec)
            denominator = n_mag * float(e)
            cos_w = float(numerator / denominator) if denominator != 0 else 0.0
            
            cross_ne = self._cross(n, e_vec)
            numerator2 = self._dot(cross_ne, h)
            denominator2 = n_mag * float(e) * h_mag
            sin_w = float(numerator2 / denominator2) if denominator2 != 0 else 0.0
            
            w_rad = self._atan2_safe(sin_w, cos_w)
        else:
            # i ≈ 0, use longitude of periapsis instead
            if HAS_FLOAT128 and isinstance(e_vec, np.ndarray):
                w_rad = self._atan2_safe(float(e_vec[1]), float(e_vec[0]))
            else:
                w_rad = self._atan2_safe(float(e_vec[1]), float(e_vec[0]))
        
        w_deg = self._rad_to_deg(w_rad)
        
        # True anomaly (nu)
        numerator = self._dot(r, e_vec)
        denominator = r_mag * float(e)
        cos_nu = float(numerator / denominator) if denominator != 0 else 0.0
        
        cross_eh = self._cross(e_vec, h)
        numerator2 = self._dot(r, cross_eh)
        denominator2 = r_mag * float(e) * h_mag
        sin_nu = float(numerator2 / denominator2) if denominator2 != 0 else 0.0
        
        nu_rad = self._atan2_safe(sin_nu, cos_nu)
        nu_deg = self._rad_to_deg(nu_rad)
        
        # Mean anomaly from true anomaly
        E_rad = self._true_anomaly_to_eccentric_anomaly(nu_rad, float(e))
        M_rad = E_rad - float(e) * math.sin(E_rad)
        M_deg = self._rad_to_deg(M_rad)
        
        # Normalize angles to [0, 360)
        Omega_deg = float(Omega_deg) % 360
        w_deg = float(w_deg) % 360
        nu_deg = float(nu_deg) % 360
        M_deg = float(M_deg) % 360
        
        return a, float(e), i_deg, Omega_deg, w_deg, nu_deg, M_deg
    
    def _compute_eccentricity_vector(self, r, v, h, mu):
        """Compute eccentricity vector."""
        # e = (v × h)/μ - r/|r|
        cross_vh = self._cross(v, h)
        r_mag = self._magnitude(r)
        mu_val = float(mu)
        
        if HAS_FLOAT128 and isinstance(cross_vh, np.ndarray):
            e_vec = cross_vh / mu_val - np.array([float(r[i])/r_mag for i in range(3)], dtype=type(cross_vh[0]))
        else:
            term1 = tuple(x / mu_val for x in cross_vh)
            term2 = tuple(x / r_mag for x in r)
            e_vec = tuple(term1[i] - term2[i] for i in range(3))
        
        return e_vec
    
    def _compute_ascending_node(self, h):
        """Compute ascending node vector."""
        if HAS_FLOAT128 and isinstance(h, np.ndarray):
            return np.array([-h[1], h[0], 0], dtype=h.dtype)
        else:
            return (-h[1], h[0], 0)
    
    def _acos_safe(self, x) -> float:
        """Safe arccos that handles values slightly outside [-1, 1]."""
        import math
        x_float = float(x)
        if x_float < -1.0:
            return math.acos(-1.0)
        elif x_float > 1.0:
            return math.acos(1.0)
        else:
            return math.acos(x_float)
    
    def _atan2_safe(self, y, x) -> float:
        """Safe atan2."""
        import math
        return math.atan2(float(y), float(x))
    
    def _sin(self, angle) -> float_type:
        """Sine function."""
        import math
        return float_type(math.sin(float(angle)))
    
    def _cos(self, angle) -> float_type:
        """Cosine function."""
        import math
        return float_type(math.cos(float(angle)))
    
    def _rad_to_deg(self, radians) -> float_type:
        """Convert radians to degrees."""
        import math
        return float_type(float(radians) * 180.0 / math.pi)
    
    def _deg_to_rad(self, degrees) -> float_type:
        """Convert degrees to radians."""
        import math
        return float_type(float(degrees) * math.pi / 180.0)
    
    def _true_anomaly_to_eccentric_anomaly(self, nu: float_type, e: float_type) -> float_type:
        """
        Convert true anomaly to eccentric anomaly.
        
        E = 2 * atan2(sqrt(1-e)*sin(nu/2), sqrt(1+e)*cos(nu/2))
        """
        nu_half = nu / float_type(2)
        sqrt_1_minus_e = (float_type(1) - e) ** float_type(0.5)
        sqrt_1_plus_e = (float_type(1) + e) ** float_type(0.5)
        
        sin_nu_half = self._sin(nu_half)
        cos_nu_half = self._cos(nu_half)
        
        num = sqrt_1_minus_e * sin_nu_half
        den = sqrt_1_plus_e * cos_nu_half
        
        E = float_type(self._atan2_safe(num, den)) * float_type(2)
        return E
    
    def display_results(self, header: Dict, data: List[OrbitalData], 
                       columns: Optional[List[str]] = None):
        """
        Display results in formatted table to terminal.
        
        Args:
            header: Header dict from parse_response
            data: List of OrbitalData points
            columns: List of column names to display
        """
        if not data:
            print("No data to display")
            return
        
        # Default columns if not specified
        if columns is None:
            columns = ['date_str', 'distance', 'orbital_speed', 
                      'semi_major_axis', 'eccentricity', 'inclination']
        
        # Print header info
        print("\n" + "="*110)
        print("NASA HORIZONS ORBITAL CALCULATION RESULTS")
        print("="*110)
        print(f"Target: {self.target_name}")
        print(f"Center: {self.center_name}")
        print(f"Reference Frame: {self.ref_frame}")
        print(f"API Version: {self.api_version}")
        print(f"Time Range: {header.get('start_time')} to {header.get('stop_time')}")
        print(f"Precision Mode: {'float128 (extended)' if self.use_float128 else 'float64 (standard)'}")
        print("="*110)
        
        # Create column headers and format strings
        col_headers = {
            'date_str': 'Date/Time (UT)',
            'distance': 'Distance (km)',
            'orbital_speed': 'Orbital Speed (km/s)',
            'x': 'X Position (km)',
            'y': 'Y Position (km)',
            'z': 'Z Position (km)',
            'vx': 'VX Velocity (km/s)',
            'vy': 'VY Velocity (km/s)',
            'vz': 'VZ Velocity (km/s)',
            'semi_major_axis': 'Semi-major Axis (km)',
            'eccentricity': 'Eccentricity',
            'inclination': 'Inclination (deg)',
            'raan': 'RAAN (deg)',
            'arg_of_perigee': 'Arg of Perigee (deg)',
            'true_anomaly': 'True Anomaly (deg)',
            'mean_anomaly': 'Mean Anomaly (deg)',
        }
        
        # Extract width from format string like "15.6f"
        col_widths = {
            'date_str': 22,
            'distance': 18,
            'orbital_speed': 18,
            'x': 18,
            'y': 18,
            'z': 18,
            'vx': 18,
            'vy': 18,
            'vz': 18,
            'semi_major_axis': 18,
            'eccentricity': 16,
            'inclination': 14,
            'raan': 14,
            'arg_of_perigee': 14,
            'true_anomaly': 14,
            'mean_anomaly': 14,
        }
        
        # Print column headers
        header_parts = []
        for col in columns:
            width = col_widths.get(col, 14)
            header_parts.append(f"{col_headers.get(col, col):^{width}}")
        
        header_line = " | ".join(header_parts)
        print(header_line)
        print("-" * (len(header_line) + (len(columns)-1)*3))
        
        # Print data rows
        for point in data:
            row_values = []
            for col in columns:
                width = col_widths.get(col, 14)
                if col == 'date_str':
                    row_values.append(f"{point.date_str:^{width}}")
                else:
                    val = getattr(point, col, None)
                    if val is None:
                        row_values.append(f"{'N/A':^{width}}")
                    else:
                        try:
                            row_values.append(f"{float(val):{width}.6f}")
                        except:
                            row_values.append(f"{'ERR':^{width}}")
            
            print(" | ".join(row_values))
        
        print("="*110)
    
    def verbose(self) -> bool:
        """Placeholder for verbose flag."""
        return False


def main():
    """Command-line interface for Horizons Calculator."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="NASA Horizons Orbital Calculator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Mars from Earth, Jan 1-20, 2006
  python horizons_calculator.py --target mars --start 2006-01-01 --stop 2006-01-20
  
  # Venus from Sun, with extended precision
  python horizons_calculator.py --target venus --center sun --start 2020-01-01 --stop 2020-02-01 --precision float128
  
  # Custom body ID with orbital elements
  python horizons_calculator.py --target 499 --start 2006-01-01 --stop 2006-01-20 --columns date_str,distance,orbital_speed,semi_major_axis,eccentricity
        """
    )
    
    parser.add_argument('--target', default='mars', 
                       help='Target body (name or Horizons ID, default: mars)')
    parser.add_argument('--center', default='earth',
                       help='Center body (name or code, default: earth)')
    parser.add_argument('--start', required=False, 
                       help='Start time (YYYY-MM-DD format)')
    parser.add_argument('--stop', required=False,
                       help='Stop time (YYYY-MM-DD format)')
    parser.add_argument('--step', default='1 d',
                       help='Step size (default: "1 d")')
    parser.add_argument('--precision', choices=['auto', 'float64', 'float128'], 
                       default='auto',
                       help='Precision mode (default: auto)')
    parser.add_argument('--columns', default='date_str,distance,orbital_speed,semi_major_axis,eccentricity,inclination',
                       help='Comma-separated list of columns to display')
    parser.add_argument('--ref-frame', default='ICRF',
                       choices=['ICRF', 'B1950'],
                       help='Reference frame (default: ICRF)')
    
    args = parser.parse_args()
    
    # Default time range if not provided
    if not args.start:
        args.start = '2006-01-01'
    if not args.stop:
        args.stop = '2006-01-20'
    
    try:
        # Create calculator
        calc = HorizonsCalculator(
            target=args.target,
            center=args.center,
            ref_frame=args.ref_frame,
            precision_mode=args.precision
        )
        
        # Fetch data
        raw_response = calc.fetch_ephemeris(args.start, args.stop, args.step)
        
        # Parse response
        header, orbital_data = calc.parse_response(raw_response)
        print(f"\nSuccessfully parsed {len(orbital_data)} ephemeris points")
        
        # Calculate derived quantities
        orbital_data = calc.calculate_derived_quantities(orbital_data)
        
        # Display results
        columns = [col.strip() for col in args.columns.split(',')]
        calc.display_results(header, orbital_data, columns)
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
