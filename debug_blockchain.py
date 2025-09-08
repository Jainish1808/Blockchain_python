#!/usr/bin/env python3
"""
Debug script to check blockchain connection and account setup
"""

import os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

def test_ganache_connection():
    """Test connection to Ganache and check accounts"""
    
    # Try both possible URLs
    urls_to_try = [
        os.getenv("GANACHE_URL", "http://127.0.0.1:8545"),
        "http://127.0.0.1:7545",  # Ganache GUI default
        "http://127.0.0.1:8545"   # Ganache CLI default
    ]
    
    print("=== Ganache Connection Test ===")
    
    for url in urls_to_try:
        print(f"\nTrying URL: {url}")
        try:
            w3 = Web3(Web3.HTTPProvider(url))
            
            if w3.is_connected():
                print(f"✅ Connected to Ganache at {url}")
                
                # Get accounts
                accounts = w3.eth.accounts
                print(f"📝 Found {len(accounts)} accounts:")
                for i, account in enumerate(accounts):
                    balance = w3.eth.get_balance(account)
                    balance_eth = w3.from_wei(balance, 'ether')
                    print(f"  {i}: {account} (Balance: {balance_eth} ETH)")
                
                # Get deployer account from env
                deployer_key = os.getenv("DEPLOYER_PRIVATE_KEY")
                if deployer_key:
                    try:
                        deployer_account = w3.eth.account.from_key(deployer_key)
                        print(f"🔑 Deployer account: {deployer_account.address}")
                        
                        if deployer_account.address in accounts:
                            print("✅ Deployer account is available in Ganache")
                        else:
                            print("❌ Deployer account NOT found in Ganache accounts")
                            print("   This will cause 'sender account not recognized' errors")
                    except Exception as e:
                        print(f"❌ Error with deployer private key: {e}")
                
                return w3, url
            else:
                print(f"❌ Could not connect to {url}")
                
        except Exception as e:
            print(f"❌ Error connecting to {url}: {e}")
    
    print("\n❌ Could not connect to any Ganache instance")
    return None, None

if __name__ == "__main__":
    w3, working_url = test_ganache_connection()
    
    if w3:
        print(f"\n=== Solution ===")
        print(f"Update your .env file with: GANACHE_URL=\"{working_url}\"")
        
        # Check if we need to import the deployer account
        deployer_key = os.getenv("DEPLOYER_PRIVATE_KEY")
        if deployer_key:
            try:
                deployer_account = w3.eth.account.from_key(deployer_key)
                accounts = w3.eth.accounts
                if deployer_account.address not in accounts:
                    print(f"\n⚠️  IMPORTANT: Import this account into Ganache:")
                    print(f"   Private Key: {deployer_key}")
                    print(f"   Address: {deployer_account.address}")
                    print(f"   Or use one of the existing Ganache accounts in your app")
            except Exception as e:
                print(f"Error checking deployer account: {e}")
    else:
        print("\n=== Troubleshooting ===")
        print("1. Make sure Ganache is running")
        print("2. Check if it's running on port 7545 (GUI) or 8545 (CLI)")
        print("3. Ensure no firewall is blocking the connection")
