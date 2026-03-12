#!/usr/bin/env python3
"""
QUICK START GUIDE - NASA Horizons Orbital Calculator
=====================================================

This file demonstrates the fastest way to get started with the calculator.
"""

# Quick Command Examples (run from terminal)
EXAMPLES = """
1. BASIC - Mars distance and speed (Jan 2006):
   python horizons_calculator.py --target mars --start 2006-01-01 --stop 2006-01-20

2. FULL ORBITAL ELEMENTS - Venus around Sun (Year 2020):
   python horizons_calculator.py --target venus --center sun \\
     --start 2020-01-01 --stop 2020-12-31 --step "30 d" \\
     --columns date_str,distance,orbital_speed,semi_major_axis,eccentricity,inclination

3. STATE VECTORS - Mars position and velocity:
   python horizons_calculator.py --target mars \\
     --columns date_str,x,y,z,vx,vy,vz,orbital_speed

4. MOON CHARACTERISTICS:
   python horizons_calculator.py --target moon --center earth \\
     --start 2025-01-01 --stop 2025-02-01 --step "3 d" \\
     --columns date_str,distance,orbital_speed,inclination

5. EXTEND PRECISION (float128 if available):
   python horizons_calculator.py --target mars --precision float128

6. CUSTOM COLUMNS - Pick exactly what you need:
   python horizons_calculator.py \\
     --columns date_str,distance,orbital_speed,semi_major_axis,eccentricity

7. DIFFERENT OBSERVERS - Jupiter from Saturn:
   python horizons_calculator.py --target jupiter --center saturn \\
     --start 2024-01-01 --stop 2024-12-31 --step "7 d"
"""

# Programmatic Usage Examples
LIBRARY_USAGE = """
from horizons_calculator import HorizonsCalculator

# Create calculator instance
calc = HorizonsCalculator(
    target='mars',        # Target body
    center='earth',       # Observer location
    ref_frame='ICRF',     # Reference frame
    precision_mode='auto' # float64 or float128 if available
)

# Fetch raw data
response = calc.fetch_ephemeris(
    start_time='2006-01-01',
    stop_time='2006-01-20',
    step_size='1 d'
)

# Parse response
header, data = calc.parse_response(response)

# Calculate orbital elements
data = calc.calculate_derived_quantities(data)

# Display results
calc.display_results(
    header, 
    data,
    columns=['date_str', 'distance', 'orbital_speed', 'semi_major_axis', 'eccentricity']
)

# Or access data programmatically
for point in data:
    print(f"{point.date_str}: Distance={point.distance:.0f} km, Speed={point.orbital_speed:.2f} km/s")
"""

# Common Body IDs and Names
BODY_REFERENCE = """
PLANETS:
  Mars = 'mars' or '499'       Earth = 'earth' or '399'
  Venus = 'venus' or '299'     Sun = 'sun' or '10'
  Mercury = 'mercury' or '199' Jupiter = 'jupiter' or '599'
  Saturn = 'saturn' or '699'   Uranus = 'uranus' or '799'
  Neptune = 'neptune' or '899' Pluto = 'pluto' or '999'

MOONS:
  Moon (Earth's) = 'moon' or '301'
  Phobos = 'phobos' or '401'    Deimos = 'deimos' or '402'

SPECIAL:
  Geocentric observer = 'geo' or '@399'
  Heliocentric (Sun-centered) = '@10'

ASTEROIDS:
  Use name (if known): 'apophis', 'ceres', 'vesta'
  Or SPK ID: '99942' (Apophis), '2000001' (Ceres)
  
  Find more at: https://ssd.jpl.nasa.gov/horizons/
"""

# Output Columns Available
COLUMNS_REFERENCE = """
Position/Time:
  date_str          - Date and time (UTC/TDB)
  distance          - Distance from center body (km)

Velocity:
  orbital_speed     - Velocity magnitude (km/s) ← USE THIS FOR ORBIT SPEED
  vx, vy, vz        - Velocity components (km/s)

State Vector:
  x, y, z           - Position components (km)

Orbital Elements (computed from state vectors):
  semi_major_axis   - Semi-major axis (km)
  eccentricity      - Orbital eccentricity (0=circle, 1=parabola)
  inclination       - Inclination angle (degrees)
  raan              - Right Ascension of Ascending Node (degrees)
  arg_of_perigee    - Argument of Perigee (degrees)
  true_anomaly      - True Anomaly (degrees)
  mean_anomaly      - Mean Anomaly (degrees)
"""

# Troubleshooting
TROUBLESHOOTING = """
PROBLEM: "requests module not found"
SOLUTION: pip install requests

PROBLEM: "float128 not available on this platform, using float64"
EXPECTED: Normal on Windows/macOS. float64 is still high precision (~15 digits).

PROBLEM: "No site matches" API error
SOLUTION: Check your --center parameter. Use formats like '@399' or 'geo'

PROBLEM: No data returned
SOLUTION: 
  1. Check target body is spelled correctly or use ID number
  2. Verify time range is within Horizons coverage
  3. Try --step "1 d" instead of narrow intervals

PROBLEM: Orbital elements show as "N/A"
SOLUTION: Likely computation error (rare). Try different target or time range.

MORE HELP:
  python horizons_calculator.py --help
  See README.md for full documentation
  Check examples.py for working examples
"""

if __name__ == "__main__":
    import sys
    
    print("\n" + "="*70)
    print("NASA HORIZONS ORBITAL CALCULATOR - QUICK START GUIDE")
    print("="*70)
    
    print("\n📋 QUICK EXAMPLES (Copy & Paste):\n")
    print(EXAMPLES)
    
    print("\n" + "="*70)
    print("📚 BODY IDS AND NAMES:\n")
    print(BODY_REFERENCE)
    
    print("\n" + "="*70)
    print("📊 AVAILABLE OUTPUT COLUMNS:\n")
    print(COLUMNS_REFERENCE)
    
    print("\n" + "="*70)
    print("🔧 PROGRAMMATIC USAGE (in Python code):\n")
    print(LIBRARY_USAGE)
    
    print("\n" + "="*70)
    print("⚠️  TROUBLESHOOTING:\n")
    print(TROUBLESHOOTING)
    
    print("\n" + "="*70)
    print("\n✅ READY TO START?\n")
    print("   Try this command:")
    print("   python horizons_calculator.py --target mars --start 2006-01-01 --stop 2006-01-20\n")
    print("   Or see all options:")
    print("   python horizons_calculator.py --help\n")
    print("="*70 + "\n")
