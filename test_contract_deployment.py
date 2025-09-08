#!/usr/bin/env python3
"""
Test contract deployment and interaction
"""

import os
import json
from web3 import Web3
from dotenv import load_dotenv

def test_contract_deployment():
    """Test if the contract is properly deployed and accessible"""
    load_dotenv()
    
    GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
    w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
    
    print("=== Contract Deployment Test ===")
    
    if not w3.is_connected():
        print("❌ Could not connect to Ganache")
        return False
    
    print(f"✅ Connected to Ganache at {GANACHE_URL}")
    
    # Check if deployed_contract.json exists
    contract_info_path = os.path.join("backend", "app", "deployed_contract.json")
    if not os.path.exists(contract_info_path):
        print(f"❌ Contract info file not found at {contract_info_path}")
        return False
    
    print(f"✅ Contract info file found")
    
    # Load contract info
    try:
        with open(contract_info_path) as f:
            contract_info = json.load(f)
            contract_address = contract_info["address"]
            contract_abi = contract_info["abi"]
        
        print(f"✅ Contract address: {contract_address}")
        
        # Check if contract exists at the address
        code = w3.eth.get_code(contract_address)
        if code == b'':
            print("❌ No contract code found at the specified address")
            print("   The contract may not be deployed or Ganache was restarted")
            return False
        
        print(f"✅ Contract code found (length: {len(code)} bytes)")
        
        # Create contract instance
        contract = w3.eth.contract(address=contract_address, abi=contract_abi)
        
        # Test basic contract calls
        try:
            # Test getDocumentHashes function
            hashes = contract.functions.getDocumentHashes().call()
            print(f"✅ Contract call successful: {len(hashes)} documents found")
            
            if len(hashes) > 0:
                print(f"   Document hashes: {[h.hex() for h in hashes]}")
            
            return True
            
        except Exception as e:
            print(f"❌ Contract call failed: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error loading contract: {e}")
        return False

def redeploy_contract():
    """Redeploy the contract if needed"""
    print("\n=== Contract Redeployment ===")
    
    # Check if deploy script exists
    deploy_script_path = "backend/scripts/deploy.py"
    if os.path.exists(deploy_script_path):
        print(f"✅ Deploy script found at {deploy_script_path}")
        print("💡 You can redeploy the contract by running:")
        print(f"   cd backend && python scripts/deploy.py")
        return True
    else:
        # Check alternative locations
        alt_paths = ["deploy_contract.py", "deploy.py", "scripts/deploy.py"]
        for path in alt_paths:
            if os.path.exists(path):
                print(f"✅ Deploy script found at {path}")
                print(f"💡 You can redeploy the contract by running:")
                print(f"   python {path}")
                return True
        
        print("❌ No deploy script found")
        return False

if __name__ == "__main__":
    success = test_contract_deployment()
    
    if not success:
        print("\n=== Troubleshooting ===")
        print("The contract deployment issue could be due to:")
        print("1. Ganache was restarted (contracts are lost)")
        print("2. Contract was not properly deployed")
        print("3. Wrong contract address in deployed_contract.json")
        
        redeploy_contract()
    else:
        print("\n✅ Contract is properly deployed and accessible!")
