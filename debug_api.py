#!/usr/bin/env python3
"""Debug script to check raw API response."""

import requests

url = "https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND='499'&OBJ_DATA='YES'&MAKE_EPHEM='YES'&EPHEM_TYPE='VECTORS'&CENTER='@399'&START_TIME='2006-01-01'&STOP_TIME='2006-01-20'&STEP_SIZE='1%20d'&REF_SYSTEM='ICRF'&OUT_UNITS='KM-S'&VEC_TABLE='2'&VEC_CORR='NONE'"

print("Making API request...")
response = requests.get(url, timeout=30)
print(f"Status code: {response.status_code}")
print(f"Response length: {len(response.text)} characters")

# Find markers
if "$$SOE" in response.text:
    soe = response.text.find("$$SOE")
    eoe = response.text.find("$$EOE")
    print(f"\nFound $$SOE at position {soe}, $$EOE at position {eoe}")
    print("\nData between markers (first 2000 chars):")
    print(response.text[soe:min(soe+2000, eoe+100)])
else:
    print("\n$$SOE marker NOT found!")
    print("\nSearching for meaningful content...")
    lines = response.text.split('\n')
    for i, line in enumerate(lines):
        print(f"Line {i}: {line[:120]}")
        if i > 80:
            break
