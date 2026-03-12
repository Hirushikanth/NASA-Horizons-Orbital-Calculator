#!/usr/bin/env python3
"""
Example usage scenarios for the NASA Horizons Orbital Calculator
"""

from horizons_calculator import HorizonsCalculator

def example_1_mars_earth_distance():
    """Example 1: Track Mars distance from Earth over time"""
    print("=" * 70)
    print("EXAMPLE 1: Mars-Earth Distance Over Time")
    print("=" * 70)
    
    calc = HorizonsCalculator(target='mars', center='earth')
    raw_response = calc.fetch_ephemeris(
        start_time='2006-01-01',
        stop_time='2006-01-30',
        step_size='5 d'
    )
    
    header, data = calc.parse_response(raw_response)
    data = calc.calculate_derived_quantities(data)
    
    calc.display_results(header, data, 
                        columns=['date_str', 'distance', 'orbital_speed'])
    print("\n")


def example_2_venus_orbital_elements():
    """Example 2: Venus orbital elements relative to the Sun"""
    print("=" * 70)
    print("EXAMPLE 2: Venus Orbital Elements (Sun-centric)")
    print("=" * 70)
    
    calc = HorizonsCalculator(target='venus', center='sun')
    raw_response = calc.fetch_ephemeris(
        start_time='2020-01-01',
        stop_time='2020-12-31',
        step_size='30 d'
    )
    
    header, data = calc.parse_response(raw_response)
    data = calc.calculate_derived_quantities(data)
    
    calc.display_results(header, data,
                        columns=['date_str', 'distance', 'orbital_speed',
                                'semi_major_axis', 'eccentricity', 
                                'inclination'])
    
    print("Notes on Venus:")
    print("- Venus orbits closer to Sun than Earth")
    print("- Low eccentricity (~0.006) makes orbit nearly circular")
    print("- Low inclination (~3.4 degrees) keeps orbit near ecliptic")
    print("\n")


def example_3_full_state_vector():
    """Example 3: Complete state vector (position and velocity)"""
    print("=" * 70)
    print("EXAMPLE 3: Mars Full State Vector")
    print("=" * 70)
    
    calc = HorizonsCalculator(target='mars', center='earth')
    raw_response = calc.fetch_ephemeris(
        start_time='2006-01-01',
        stop_time='2006-01-05',
        step_size='1 d'
    )
    
    header, data = calc.parse_response(raw_response)
    data = calc.calculate_derived_quantities(data)
    
    calc.display_results(header, data,
                        columns=['date_str', 'x', 'y', 'z',
                                'vx', 'vy', 'vz', 'orbital_speed'])
    
    print("\nState Vector Components:")
    print("- Position (x, y, z): Cartesian coordinates in km")
    print("- Velocity (vx, vy, vz): Velocity components in km/s")
    print("- Reference Frame: ICRF (Barycentric)")
    print("\n")


def example_4_moon_orbit():
    """Example 4: Moon's orbital characteristics"""
    print("=" * 70)
    print("EXAMPLE 4: Moon Orbital Characteristics (Earth-centric)")
    print("=" * 70)
    
    calc = HorizonsCalculator(target='moon', center='earth')
    raw_response = calc.fetch_ephemeris(
        start_time='2025-01-01',
        stop_time='2025-02-01',
        step_size='7 d'
    )
    
    header, data = calc.parse_response(raw_response)
    data = calc.calculate_derived_quantities(data)
    
    calc.display_results(header, data,
                        columns=['date_str', 'distance', 'orbital_speed',
                                'semi_major_axis', 'eccentricity',
                                'inclination'])
    
    print("\nMoon Orbital Facts:")
    print("- Average distance: ~384,400 km")
    print("- Eccentricity: ~0.0549 (somewhat elliptical)")
    print("- Inclination: ~5.1 degrees to ecliptic plane")
    print("- Orbital period: ~27.3 days")
    print("\n")


def example_5_precision_comparison():
    """Example 5: Compare float64 vs float128 precision"""
    print("=" * 70)
    print("EXAMPLE 5: Precision Mode Demonstration")
    print("=" * 70)
    
    # Float64 (default)
    print("\nFloat64 Precision Mode:")
    calc64 = HorizonsCalculator(target='mars', center='earth', 
                               precision_mode='float64')
    raw_response = calc64.fetch_ephemeris(
        start_time='2006-01-01',
        stop_time='2006-01-01',
        step_size='1 d'
    )
    header, data = calc64.parse_response(raw_response)
    data = calc64.calculate_derived_quantities(data)
    
    if data:
        point = data[0]
        print(f"  Distance: {point.distance:.15f} km")
        print(f"  Speed: {point.orbital_speed:.15f} km/s")
    
    # Float128 (if available)
    print("\nFloat128 Precision Mode:")
    calc128 = HorizonsCalculator(target='mars', center='earth',
                                precision_mode='float128')
    if calc128.use_float128:
        print("  Float128 available on this system")
        print("  (Would provide ~34 significant digits vs ~15 for float64)")
    else:
        print("  Float128 not available on this system")
        print("  Falling back to float64")
    print("\n")


def example_6_asteroids():
    """Example 6: Asteroid tracking (if available)"""
    print("=" * 70)
    print("EXAMPLE 6: Asteroid Tracking Example")
    print("=" * 70)
    
    # Note: Apophis is a well-known asteroid often available in current Horizons data
    try:
        calc = HorizonsCalculator(target='99942', center='earth')  # Apophis SPK ID
        raw_response = calc.fetch_ephemeris(
            start_time='2025-03-01',
            stop_time='2025-03-31',
            step_size='7 d'
        )
        
        header, data = calc.parse_response(raw_response)
        data = calc.calculate_derived_quantities(data)
        
        calc.display_results(header, data,
                            columns=['date_str', 'distance', 'orbital_speed'])
    except Exception as e:
        print(f"Note: This example requires specific asteroid data from Horizons.")
        print(f"Error: {e}")
        print("\nTo use asteroids:")
        print("- Look up the asteroid name or SPK ID on Horizons")
        print("- Use the ID as the target parameter")
        print("- Example: python horizons_calculator.py --target 99942")
    
    print("\n")


if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║ NASA Horizons Orbital Calculator - Example Usage Scenarios  ║")
    print("╚" + "=" * 68 + "╝")
    print("\n")
    
    # Run examples
    example_1_mars_earth_distance()
    example_2_venus_orbital_elements()
    example_3_full_state_vector()
    example_4_moon_orbit()
    example_5_precision_comparison()
    example_6_asteroids()
    
    print("=" * 70)
    print("Examples Complete!")
    print("=" * 70)
    print("\nFor more information, see README.md or run:")
    print("  python horizons_calculator.py --help")
    print("\n")
