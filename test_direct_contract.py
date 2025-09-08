#!/usr/bin/env python3
"""
Direct test of the contract function to isolate the issue
"""

import os
import json
import hashlib
from web3 import Web3
from dotenv import load_dotenv

def test_direct_contract_interaction():
    """Test the contract function directly to see if the issue is in our backend code"""
    load_dotenv()
    
    print("=== Direct Contract Interaction Test ===")
    
    # Connect to Ganache
    GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
    deployer_private_key = os.getenv("DEPLOYER_PRIVATE_KEY")
    
    w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
    if not w3.is_connected():
        print("❌ Could not connect to Ganache")
        return
    
    print(f"✅ Connected to Ganache")
    
    # Load contract
    contract_info_path = "backend/app/deployed_contract.json"
    with open(contract_info_path) as f:
        contract_info = json.load(f)
        contract_address = contract_info["address"]
        contract_abi = contract_info["abi"]
    
    contract = w3.eth.contract(address=contract_address, abi=contract_abi)
    deployer_account = w3.eth.account.from_key(deployer_private_key)
    
    print(f"✅ Contract loaded at {contract_address}")
    print(f"✅ Deployer account: {deployer_account.address}")
    
    # Check deployer balance
    balance = w3.eth.get_balance(deployer_account.address)
    balance_eth = w3.from_wei(balance, 'ether')
    print(f"✅ Deployer balance: {balance_eth} ETH")
    
    # Test data (simple)
    test_metadata = "Simple test metadata for direct contract test"
    test_file_hash = hashlib.sha256(b"test file content").hexdigest()
    
    print(f"📝 Test metadata: {test_metadata}")
    print(f"📝 Test file hash: {test_file_hash}")
    
    try:
        # Test 1: Try calling the function to estimate gas
        print("\n=== Gas Estimation ===")
        function_call = contract.functions.addDocument(test_metadata, bytes.fromhex(test_file_hash))
        estimated_gas = function_call.estimate_gas({'from': deployer_account.address})
        print(f"✅ Estimated gas: {estimated_gas}")
        
        # Test 2: Try the actual transaction
        print("\n=== Transaction Test ===")
        nonce = w3.eth.get_transaction_count(deployer_account.address)
        
        transaction = function_call.build_transaction({
            'from': deployer_account.address,
            'nonce': nonce,
            'gas': estimated_gas + 50000,  # Add buffer
            'gasPrice': w3.eth.gas_price,
        })
        
        print(f"📝 Transaction details:")
        print(f"   Gas limit: {transaction['gas']}")
        print(f"   Gas price: {transaction['gasPrice']}")
        print(f"   Nonce: {transaction['nonce']}")
        
        # Sign and send
        signed_txn = w3.eth.account.sign_transaction(transaction, deployer_private_key)
        tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
        
        print(f"✅ Transaction sent: {tx_hash.hex()}")
        
        # Wait for receipt
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        print(f"✅ Transaction mined in block: {receipt.blockNumber}")
        print(f"✅ Gas used: {receipt.gasUsed}")
        
        # Verify the document was added
        doc_hashes = contract.functions.getDocumentHashes().call()
        print(f"✅ Total documents after test: {len(doc_hashes)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Direct contract test failed:")
        print(f"   Error type: {type(e).__name__}")
        print(f"   Error message: {str(e)}")
        
        # Check specific error types
        error_str = str(e).lower()
        if "revert" in error_str:
            print("   💡 This is a contract revert - check contract logic")
        elif "out of gas" in error_str:
            print("   💡 Still a gas issue - need even higher gas limit")
        elif "nonce" in error_str:
            print("   💡 Nonce issue - account state problem")
        
        return False

if __name__ == "__main__":
    success = test_direct_contract_interaction()
    if success:
        print("\n✅ Direct contract interaction works!")
        print("   Issue might be in the backend metadata processing")
    else:
        print("\n❌ Direct contract interaction failed")
        print("   Issue is at the blockchain level")
