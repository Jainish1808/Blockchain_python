#!/usr/bin/env python3
"""
Test the exact scenario from the backend with real encrypted metadata
"""

import os
import json
import hashlib
from web3 import Web3
from dotenv import load_dotenv
from cryptography.fernet import Fernet
import base64

def encrypt_data(key_material: str, data: bytes) -> bytes:
    """
    Encrypts data using Fernet symmetric encryption with a key derived from the provided material.
    """
    try:
        # Create a consistent 32-byte key from the key material
        key_bytes = hashlib.sha256(key_material.encode()).digest()
        
        # Fernet requires a base64-encoded 32-byte key
        fernet_key = base64.urlsafe_b64encode(key_bytes)
        fernet = Fernet(fernet_key)
        
        # Encrypt the data
        encrypted_data = fernet.encrypt(data)
        return encrypted_data
        
    except Exception as e:
        print(f"Encryption error: {e}")
        raise ValueError(f"Encryption failed: {str(e)}")

def test_with_encrypted_metadata():
    """Test contract with the same encrypted metadata format as the backend"""
    load_dotenv()
    
    print("=== Testing with Real Encrypted Metadata ===")
    
    # Setup
    GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
    deployer_private_key = os.getenv("DEPLOYER_PRIVATE_KEY")
    
    w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
    if not w3.is_connected():
        print("❌ Could not connect to Ganache")
        return
    
    # Load contract
    contract_info_path = "backend/app/deployed_contract.json"
    with open(contract_info_path) as f:
        contract_info = json.load(f)
        contract_address = contract_info["address"]
        contract_abi = contract_info["abi"]
    
    contract = w3.eth.contract(address=contract_address, abi=contract_abi)
    deployer_account = w3.eth.account.from_key(deployer_private_key)
    
    print(f"✅ Setup complete")
    
    # Create test metadata exactly like the backend does
    original_metadata = {
        "title": "Test Document",
        "author": "Test Author",
        "creation_date": "2025-09-08",
        "summary": "This is a test document for debugging the encryption issue",
        "keywords": ["test", "debug", "blockchain"]
    }
    
    metadata_with_owner = {
        "original_metadata": json.dumps(original_metadata),
        "actual_owner": "0xC9a3A69FC5c13638A04DC17E8655740c6f3516fC",
        "uploaded_by_service": True
    }
    
    metadata_str_with_owner = json.dumps(metadata_with_owner)
    print(f"📝 Metadata string length: {len(metadata_str_with_owner)}")
    
    # Encrypt exactly like the backend
    try:
        public_key = "test_encryption_key_123"
        encrypted_metadata = encrypt_data(public_key, metadata_str_with_owner.encode('utf-8'))
        print(f"✅ Encryption successful, size: {len(encrypted_metadata)} bytes")
        
        # Convert to hex like the backend
        encrypted_metadata_hex = encrypted_metadata.hex()
        print(f"✅ Hex conversion successful, length: {len(encrypted_metadata_hex)} characters")
        print(f"   Hex preview: {encrypted_metadata_hex[:100]}...")
        
    except Exception as e:
        print(f"❌ Encryption/hex conversion failed: {e}")
        return False
    
    # Test file hash
    test_file_content = b"Test file content for debugging"
    file_hash = hashlib.sha256(test_file_content).hexdigest()
    print(f"📝 File hash: {file_hash}")
    
    try:
        # Test gas estimation with real encrypted data
        function_call = contract.functions.addDocument(encrypted_metadata_hex, bytes.fromhex(file_hash))
        estimated_gas = function_call.estimate_gas({'from': deployer_account.address})
        print(f"✅ Gas estimation with encrypted data: {estimated_gas}")
        
        # Build and send transaction
        nonce = w3.eth.get_transaction_count(deployer_account.address)
        
        transaction = function_call.build_transaction({
            'from': deployer_account.address,
            'nonce': nonce,
            'gas': 1000000,  # Same as backend
            'gasPrice': w3.eth.gas_price,
        })
        
        print(f"📝 Transaction built successfully")
        
        # Sign and send
        signed_txn = w3.eth.account.sign_transaction(transaction, deployer_private_key)
        tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
        
        print(f"✅ Transaction sent: {tx_hash.hex()}")
        
        # Wait for receipt
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        print(f"✅ Transaction successful!")
        print(f"   Block: {receipt.blockNumber}")
        print(f"   Gas used: {receipt.gasUsed}")
        
        return True
        
    except Exception as e:
        print(f"❌ Transaction with encrypted metadata failed:")
        print(f"   Error type: {type(e).__name__}")
        print(f"   Error message: {str(e)}")
        
        # Check if it's a data size issue
        if len(encrypted_metadata_hex) > 50000:  # Very long hex string
            print(f"   💡 Encrypted data might be too large: {len(encrypted_metadata_hex)} chars")
        
        return False

if __name__ == "__main__":
    success = test_with_encrypted_metadata()
    if success:
        print("\n✅ Encrypted metadata test passed!")
        print("   The issue might be elsewhere in the backend")
    else:
        print("\n❌ Encrypted metadata test failed")
        print("   This is the source of the backend issue")
