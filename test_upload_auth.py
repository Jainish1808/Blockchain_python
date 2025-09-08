#!/usr/bin/env python3
"""
Test the upload endpoint with proper authentication
"""

import requests
import json
import os
import time
from web3 import Web3
from eth_account.messages import encode_defunct

# Configuration
BASE_URL = "http://localhost:8000"
GANACHE_URL = "http://127.0.0.1:7545"
TEST_FILE_PATH = "upload_test.txt"

def create_test_file():
    """Create a test file"""
    content = f"Test document for upload verification\nTimestamp: {time.time()}"
    with open(TEST_FILE_PATH, "w") as f:
        f.write(content)
    print(f"✅ Created test file: {TEST_FILE_PATH}")

def test_upload_with_auth():
    """Test upload with proper authentication"""
    print("=== Upload Test with Authentication ===\n")
    
    # Create test file
    create_test_file()
    
    try:
        # Connect to Ganache to get a test account
        w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
        if not w3.is_connected():
            print("❌ Could not connect to Ganache")
            return
        
        accounts = w3.eth.accounts
        if not accounts:
            print("❌ No accounts found in Ganache")
            return
        
        test_address = accounts[0]
        print(f"✅ Using test account: {test_address}")
        
        # We'll need the private key for this account to sign messages
        # For Ganache, the first account typically has this private key:
        test_private_key = "0x4f3edf983ac636a65a842ce7c78d9aa706d3b113bce9c46f30d7d21715b23b1d"
        
        # Step 1: Get nonce
        response = requests.get(f"{BASE_URL}/auth/nonce?publicAddress={test_address}")
        if response.status_code != 200:
            print(f"❌ Failed to get nonce: {response.status_code}")
            return
        
        nonce_data = response.json()
        nonce = nonce_data['nonce']
        print(f"✅ Got nonce: {nonce}")
        
        # Step 2: Sign the nonce
        message = f"Signing a one-time nonce: {nonce}"
        encoded_message = encode_defunct(text=message)
        
        # Sign with the test account's private key
        account = w3.eth.account.from_key(test_private_key)
        signature = account.sign_message(encoded_message)
        signature_hex = signature.signature.hex()
        
        print(f"✅ Signed message with signature: {signature_hex[:20]}...")
        
        # Step 3: Login
        login_data = {
            "publicAddress": test_address,
            "signature": signature_hex
        }
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code != 200:
            print(f"❌ Login failed: {response.status_code} - {response.text}")
            return
        
        token_data = response.json()
        token = token_data['token']
        print(f"✅ Got JWT token: {token[:20]}...")
        
        # Step 4: Upload with authentication
        headers = {
            'Authorization': f'Bearer {token}'
        }
        
        with open(TEST_FILE_PATH, "rb") as f:
            files = {"file": f}
            data = {"public_key": "test_encryption_key_123"}
            response = requests.post(f"{BASE_URL}/upload", files=files, data=data, headers=headers)
        
        print(f"\nUpload response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Upload successful!")
            print(f"   Transaction Hash: {result.get('transaction_hash', 'N/A')}")
            print(f"   Block Number: {result.get('block_number', 'N/A')}")
            print(f"   File Hash: {result.get('file_hash', 'N/A')}")
        else:
            print(f"❌ Upload failed: {response.text}")
    
    except Exception as e:
        print(f"❌ Error during test: {e}")
    
    finally:
        # Cleanup
        try:
            os.remove(TEST_FILE_PATH)
            print(f"\n✅ Cleaned up test file")
        except FileNotFoundError:
            pass

if __name__ == "__main__":
    test_upload_with_auth()
