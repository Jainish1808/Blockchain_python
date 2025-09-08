#!/usr/bin/env python3
"""
Test Web3 transaction signing with the current version
"""

import os
from web3 import Web3
from dotenv import load_dotenv

def test_web3_signing():
    """Test Web3 transaction signing to verify the API"""
    load_dotenv()
    
    GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
    deployer_private_key = os.getenv("DEPLOYER_PRIVATE_KEY")
    
    print(f"=== Web3 Transaction Signing Test ===")
    
    try:
        import web3
        print(f"Web3 version: {web3.__version__}")
    except:
        print("Web3 version: Could not determine")
    
    try:
        # Connect to Ganache
        w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
        
        if not w3.is_connected():
            print("❌ Could not connect to Ganache")
            return False
        
        print(f"✅ Connected to Ganache at {GANACHE_URL}")
        
        # Get deployer account
        deployer_account = w3.eth.account.from_key(deployer_private_key)
        print(f"✅ Deployer account: {deployer_account.address}")
        
        # Check balance
        balance = w3.eth.get_balance(deployer_account.address)
        balance_eth = w3.from_wei(balance, 'ether')
        print(f"✅ Account balance: {balance_eth} ETH")
        
        # Test transaction signing (simple transfer)
        test_transaction = {
            'to': deployer_account.address,  # Send to self
            'value': w3.to_wei(0, 'ether'),  # 0 ETH
            'gas': 21000,
            'gasPrice': w3.eth.gas_price,
            'nonce': w3.eth.get_transaction_count(deployer_account.address),
        }
        
        # Sign the transaction
        signed_txn = w3.eth.account.sign_transaction(test_transaction, deployer_private_key)
        
        # Check available attributes
        print(f"✅ Signed transaction attributes: {dir(signed_txn)}")
        
        # Test the correct attribute
        if hasattr(signed_txn, 'raw_transaction'):
            print("✅ Using 'raw_transaction' attribute (Web3.py v7+)")
            raw_tx = signed_txn.raw_transaction
        elif hasattr(signed_txn, 'rawTransaction'):
            print("✅ Using 'rawTransaction' attribute (Web3.py v6-)")
            raw_tx = signed_txn.rawTransaction
        else:
            print("❌ No valid raw transaction attribute found")
            return False
        
        print(f"✅ Raw transaction length: {len(raw_tx)} bytes")
        print("✅ Transaction signing test successful!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_web3_signing()
