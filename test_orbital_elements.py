#!/usr/bin/env python3
"""Test orbital element calculations."""

import sys
sys.path.insert(0, '/Users/hirushikanth/Documents/Projects/Tests')

from horizons_calculator import HorizonsCalculator, OrbitalData

# Create test data point from Mars example
data = OrbitalData(
    jd=2453736.5,
    date_str="2006-Jan-01 00:00",
    x=8.749529336825952E+07,
    y=7.604048138846333E+07,
    z=3.126488427759476E+06,
    vx=7.367178836598974E+00,
    vy=1.398625134300656E+01,
    vz=7.299094509021016E-01
)

calc = HorizonsCalculator()

# Try to compute orbital elements
try:
    r = (float(data.x), float(data.y), float(data.z))
    v = (float(data.vx), float(data.vy), float(data.vz))
    
    print(f"Position: r = {r}")
    print(f"Velocity: v = {v}")
    
    mu = 132712440041.939400
    
    a, e, i, raan, w, nu, M = calc._compute_orbital_elements(r, v, mu)
    
    print(f"\nOrbital Elements:")
    print(f"  Semi-major axis: {a:.2f} km")
    print(f"  Eccentricity: {e:.8f}")
    print(f"  Inclination: {i:.4f} degrees")
    print(f"  RAAN: {raan:.4f} degrees")
    print(f"  Arg of Perigee: {w:.4f} degrees")
    print(f"  True Anomaly: {nu:.4f} degrees")
    print(f"  Mean Anomaly: {M:.4f} degrees")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
