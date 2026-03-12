# NASA Horizons Orbital Calculator

A Python script that fetches high-precision orbital data from NASA's Horizons API and calculates orbital speed, position, and orbital elements with extended precision support (float128).

**Credits:** Created as a personal "vibe coded" project. Data and ephemeris provided by NASA JPL Horizons API; thanks to NASA and all contributors for the documentation and orbital data.

## Features

- **High-Precision Orbital Data**: Fetches accurate state vectors from NASA JPL's Horizons API
- **Configurable Celestial Bodies**: Track any planet, moon, asteroid, or comet available in Horizons
- **Orbital Calculations**: Computes:
  - Orbital speed (velocity magnitude)
  - Distance from center body
  - Semi-major axis
  - Eccentricity
  - Inclination
  - Right Ascension of Ascending Node (RAAN)
  - Argument of Perigee
  - True Anomaly
  - Mean Anomaly
- **Extended Precision**: Gracefully supports float128 (quad precision) on capable systems, falls back to float64
- **Flexible Output**: Display selected columns in formatted tables
- **CLI Interface**: Easy command-line usage with sensible defaults

## Installation

### Requirements
- Python 3.6+
- requests library
- numpy (optional, for float128 support on some systems)

### Setup

```bash
# Install dependencies
pip install requests numpy

# Or use the provided virtual environment setup:
python3 -m venv .venv
source .venv/bin/activate
pip install requests numpy
```

## Usage

### Basic Example: Mars from Earth

```bash
python horizons_calculator.py --target mars --start 2006-01-01 --stop 2006-01-20
```

### Command-Line Options

```
--target BODY       Target body (name or Horizons ID, default: mars)
                    Examples: mars, venus, 499, moon, ceres
                    
--center BODY       Center body (name or code, default: earth)
                    Examples: earth, sun, jupiter, @399
                    
--start DATE        Start time (YYYY-MM-DD format)
                    Default: 2006-01-01
                    
--stop DATE         Stop time (YYYY-MM-DD format)
                    Default: 2006-01-20
                    
--step INTERVAL     Step size (default: "1 d")
                    Examples: "1 d", "12 h", "30 m"
                    
--columns LIST      Comma-separated list of columns to display
                    Available: date_str, distance, orbital_speed, x, y, z,
                              vx, vy, vz, semi_major_axis, eccentricity,
                              inclination, raan, arg_of_perigee, 
                              true_anomaly, mean_anomaly
                    
--precision MODE    Precision mode: "auto", "float64", or "float128"
                    Default: "auto" (uses float128 if available)
                    
--ref-frame FRAME   Reference frame: "ICRF" or "B1950"
                    Default: ICRF
```

### Examples

#### 1. Venus orbital speed and position relative to Sun

```bash
python horizons_calculator.py --target venus --center sun \
  --start 2020-01-01 --stop 2020-02-01 --step "7 d" \
  --columns date_str,distance,orbital_speed,semi_major_axis,eccentricity
```

Output:
```
================================================================================
NASA HORIZONS ORBITAL CALCULATION RESULTS
================================================================================
Target: Venus (299)
Center: Sun (10)
Reference Frame: ICRF
API Version: 1.2
...
        Date/Time (UT)     |   Distance (km)    | Orbital Speed (km/s) | ...
------------------------------------------------------------------------
2020-Jan-01 00:00:00.0000 |    107884231.120000 |          35.175812 | ...
2020-Jan-08 00:00:00.0000 |    105821234.550000 |          35.421603 | ...
```

#### 2. Full state vector for Mars (high precision)

```bash
python horizons_calculator.py --target mars --start 2006-01-01 --stop 2006-01-02 \
  --columns date_str,x,y,z,vx,vy,vz,orbital_speed \
  --precision float128
```

#### 3. Detailed orbital elements for Moon

```bash
python horizons_calculator.py --target moon --center earth \
  --start 2025-01-01 --stop 2025-01-31 --step "3 d" \
  --columns date_str,distance,orbital_speed,semi_major_axis,eccentricity,inclination,raan
```

#### 4. Asteroid tracking (Example: Apophis)

```bash
python horizons_calculator.py --target apophis --center earth \
  --start 2030-03-01 --stop 2030-03-31 --step "6 h" \
  --columns date_str,distance,orbital_speed
```

## Body ID Reference

### Planets
- `sun` / `10`
- `mercury` / `199`
- `venus` / `299`
- `earth` / `399`
- `mars` / `499`
- `jupiter` / `599`
- `saturn` / `699`
- `uranus` / `799`
- `neptune` / `899`
- `pluto` / `999`

### Other
- `moon` / `301`
- `geo` / `500@399` (Geocentric, for observer perspective)

### Custom Bodies
Use Horizons designations like `apophis`, `ceres`, or SPK IDs

For a complete list, consult [NASA Horizons Documentation](https://ssd.jpl.nasa.gov/horizons/manual.html)

## Output Columns Explained

| Column | Meaning |
|--------|---------|
| `date_str` | Date and time (UTC/TDB) |
| `distance` | Distance from center body (km) |
| `orbital_speed` | Velocity magnitude (km/s) |
| `x`, `y`, `z` | Position components in reference frame (km) |
| `vx`, `vy`, `vz` | Velocity components in reference frame (km/s) |
| `semi_major_axis` | Semi-major axis of osculating orbit (km) |
| `eccentricity` | Eccentricity (0 = circular, 1 = parabolic) |
| `inclination` | Orbital inclination (degrees) |
| `raan` | Right Ascension of Ascending Node (degrees) |
| `arg_of_perigee` | Argument of Perigee (degrees) |
| `true_anomaly` | True Anomaly (degrees) |
| `mean_anomaly` | Mean Anomaly (degrees) |

## Implementation Details

### API Communication
- Uses NASA JPL Horizons REST API
- Requests VECTORS ephemeris type for state vectors
- Text format response parsing
- Automatic error handling and retry logic

### Orbital Element Computation
Converts Cartesian state vectors (position, velocity) to osculating orbital elements using:
- Specific orbital energy for semi-major axis
- Angular momentum vector for inclination and related elements
- Eccentricity vector method for orbit orientation
- Kepler's equation solution for anomalies

### Precision Handling
- **Default**: float64 (double precision, ~15-17 significant digits)
- **Extended**: float128 (quad precision on capable systems, ~34 significant digits)
- Graceful fallback if float128 unavailable
- All calculations maintain numerical precision through intermediate steps

## Limitations

1. **Float128 Availability**: Not available on all platforms (e.g., some Windows/ARM systems). Script defaults to float64 with warning.

2. **API Rate Limits**: NASA Horizons API has reasonable rate limits; respect them for batch queries.

3. **Time Coverage**: Horizons has data predictions up to specific dates (typically a few years into the future for some objects).

4. **Small Body Uncertainties**: Asteroids and comets may have orbital uncertainties not reflected in computed elements.

## Advanced Usage

### Programmatic Use

```python
from horizons_calculator import HorizonsCalculator

# Create calculator
calc = HorizonsCalculator(target='mars', center='earth', precision_mode='float128')

# Fetch ephemeris
raw_response = calc.fetch_ephemeris('2006-01-01', '2006-01-20', step_size='1 d')

# Parse response
header, orbital_data = calc.parse_response(raw_response)

# Calculate derived quantities
orbital_data = calc.calculate_derived_quantities(orbital_data)

# Display results
calc.display_results(header, orbital_data, 
                    columns=['date_str', 'distance', 'orbital_speed', 
                            'semi_major_axis', 'eccentricity'])
```

## Data Source

All data comes from NASA JPL's Horizons ephemeris computation system:
- **System**: JPL Horizons
- **API**: https://ssd-api.jpl.nasa.gov/doc/horizons.html
- **Documentation**: https://ssd.jpl.nasa.gov/horizons/manual.html
- **Authority**: Solar System Dynamics Group, Jet Propulsion Laboratory

## References

1. Standish, E. M. et al. (2002), "The Astronomical Unit Now", Proceedings of the International Astronomical Union, vol. 261, pp. 1-7
2. Vallado, D. A., Crawford, P., Hujsak, R., & Kelso, T. S. (2006), "Revisiting Spacetrack Report #3", AIAA 2006-6753
3. NASA JPL Horizons Manual: https://ssd.jpl.nasa.gov/horizons/manual.html

## License

This script is provided as-is for educational and research purposes. NASA Horizons data is public domain.

## Author Notes

Created March 2026 as a high-precision orbital analysis tool for celestial mechanics applications.

---

For issues, questions, or feedback, refer to the NASA Horizons documentation or contact NASA JPL.
