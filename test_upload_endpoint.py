#!/usr/bin/env python3
"""
Test the upload endpoint with a simple HTTP request to bypass Gemini issues
"""

import requests
import json

def test_upload_endpoint():
    """Test the upload endpoint directly"""
    
    print("=== Testing Upload Endpoint ===")
    
    # Test data
    base_url = "http://localhost:8000"
    
    # Register a user first
    register_data = {
        "username": "testuser3",
        "password": "testpass123"
    }
    
    try:
        print("📝 Registering user...")
        register_response = requests.post(f"{base_url}/auth/register", json=register_data)
        print(f"   Status: {register_response.status_code}")
        if register_response.status_code != 200:
            print(f"   Error: {register_response.text}")
            return False
        
        token = register_response.json()["access_token"]
        print(f"✅ User registered, token: {token[:20]}...")
        
    except Exception as e:
        print(f"❌ Registration failed: {e}")
        return False
    
    # Test the upload
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create a simple test file
    test_content = b"This is a test document for debugging the upload process."
    
    files = {
        'file': ('test.txt', test_content, 'text/plain')
    }
    
    data = {
        'public_key': 'test_encryption_key_123'
    }
    
    try:
        print("📤 Testing upload...")
        upload_response = requests.post(f"{base_url}/upload", headers=headers, files=files, data=data)
        print(f"   Status: {upload_response.status_code}")
        print(f"   Response: {upload_response.text}")
        
        if upload_response.status_code == 200:
            print("✅ Upload successful!")
            return True
        else:
            print(f"❌ Upload failed with status {upload_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Upload request failed: {e}")
        return False

if __name__ == "__main__":
    success = test_upload_endpoint()
    if success:
        print("\n✅ Upload test passed!")
    else:
        print("\n❌ Upload test failed")
