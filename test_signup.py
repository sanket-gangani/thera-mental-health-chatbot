#!/usr/bin/env python3
"""
Test signup functionality directly
"""

import requests
import json

# Test data
signup_data = {
    "name": "Test NewUser",
    "username": "testnewuser",
    "email": "testnew@example.com",
    "password": "test123",
    "emergencyName": "",
    "emergencyPhone": ""
}

print("🧪 Testing Signup Endpoint")
print("=" * 50)
print(f"Data: {json.dumps(signup_data, indent=2)}")
print()

try:
    response = requests.post(
        'http://localhost:5004/signup',
        json=signup_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.json().get('success'):
        print("\n✅ Signup successful!")
    else:
        print(f"\n❌ Signup failed: {response.json().get('error')}")
        
except Exception as e:
    print(f"\n❌ Error: {e}")
