#!/usr/bin/env python3
"""
Test upload with gas debugging
"""

import requests
import json
import os
import time
from web3 import Web3
from eth_account.messages import encode_defunct

BASE_URL = "http://localhost:8002"
GANACHE_URL = "http://127.0.0.1:7545"

def test_upload_with_gas_debugging():
    """Test upload to see gas estimation in action"""
    print("=== Upload Test with Gas Debugging ===\n")
    
    # Create a small test file
    test_file = "gas_test.txt"
    with open(test_file, "w") as f:
        f.write("Small test file for gas debugging\nThis should not cause out of gas errors.")
    
    try:
        # Connect to Ganache and get a test account
        w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
        if not w3.is_connected():
            print("❌ Could not connect to Ganache")
            return
        
        accounts = w3.eth.accounts
        test_address = accounts[0]
        # Use the known private key for the first Ganache account
        test_private_key = "0x4f3edf983ac636a65a842ce7c78d9aa706d3b113bce9c46f30d7d21715b23b1d"
        
        print(f"✅ Using test account: {test_address}")
        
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
        
        account = w3.eth.account.from_key(test_private_key)
        signature = account.sign_message(encoded_message)
        signature_hex = signature.signature.hex()
        
        print(f"✅ Signed message")
        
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
        print(f"✅ Got JWT token")
        
        # Step 4: Upload with authentication
        headers = {
            'Authorization': f'Bearer {token}'
        }
        
        with open(test_file, "rb") as f:
            files = {"file": f}
            data = {"public_key": "simple_test_key"}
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
            if "out of gas" in response.text.lower():
                print("   This is still a gas limit issue")
            elif "blockchain transaction failed" in response.text.lower():
                print("   Check the backend logs for detailed gas estimation info")
    
    except Exception as e:
        print(f"❌ Error during test: {e}")
    
    finally:
        # Cleanup
        try:
            os.remove(test_file)
            print(f"\n✅ Cleaned up test file")
        except FileNotFoundError:
            pass

if __name__ == "__main__":
    test_upload_with_gas_debugging()
