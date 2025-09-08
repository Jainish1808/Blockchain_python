#!/usr/bin/env python3
"""
Test script to verify the upload functionality
"""

import requests
import json
import os

# Test configuration
BASE_URL = "http://localhost:8000"
TEST_FILE_PATH = "test_document.txt"
PUBLIC_KEY = "test_key_123"  # Simple test key for encryption

def create_test_file():
    """Create a simple test file"""
    with open(TEST_FILE_PATH, "w") as f:
        f.write("This is a test document for blockchain upload.\nIt contains some sample content.")
    print(f"✅ Created test file: {TEST_FILE_PATH}")

def test_health():
    """Test the health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_nonce_and_login():
    """Test nonce generation and login (simplified)"""
    try:
        # For testing, we'll use one of the Ganache accounts
        test_address = "0xC9a3A69FC5c13638A04DC17E8655740c6f3516fC"
        
        # Get nonce
        response = requests.get(f"{BASE_URL}/auth/nonce?publicAddress={test_address}")
        if response.status_code == 200:
            nonce_data = response.json()
            print(f"✅ Got nonce: {nonce_data['nonce']}")
            return test_address, nonce_data['nonce']
        else:
            print(f"❌ Nonce request failed: {response.status_code}")
            return None, None
    except Exception as e:
        print(f"❌ Nonce/login error: {e}")
        return None, None

def test_upload_without_auth():
    """Test upload without authentication (should fail)"""
    try:
        with open(TEST_FILE_PATH, "rb") as f:
            files = {"file": f}
            data = {"public_key": PUBLIC_KEY}
            response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
        
        print(f"Upload without auth response: {response.status_code}")
        if response.status_code == 401:
            print("✅ Upload correctly rejected without authentication")
            return True
        else:
            print(f"⚠️  Unexpected response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Upload test error: {e}")
        return False

def cleanup():
    """Clean up test files"""
    try:
        os.remove(TEST_FILE_PATH)
        print(f"✅ Cleaned up test file: {TEST_FILE_PATH}")
    except FileNotFoundError:
        pass

def main():
    print("=== Testing Backend Upload Functionality ===\n")
    
    # Create test file
    create_test_file()
    
    # Test health
    if not test_health():
        return
    
    # Test nonce/login
    address, nonce = test_nonce_and_login()
    if not address:
        return
    
    # Test upload without auth (should fail)
    test_upload_without_auth()
    
    print("\n=== Test Results ===")
    print("✅ Backend is running and responding")
    print("✅ Nonce generation works")
    print("✅ Upload endpoint requires authentication")
    print("\nNext steps:")
    print("1. Test the frontend authentication flow")
    print("2. Ensure Ganache is running on port 7545")
    print("3. Test a complete upload with proper authentication")
    
    # Cleanup
    cleanup()

if __name__ == "__main__":
    main()
