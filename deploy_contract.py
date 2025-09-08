import json
import os
from web3 import Web3
from dotenv import load_dotenv

def deploy_contract():
    load_dotenv()

    # Configuration
    GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
    DEPLOYER_PRIVATE_KEY = os.getenv("DEPLOYER_PRIVATE_KEY")

    if not GANACHE_URL or not DEPLOYER_PRIVATE_KEY:
        raise Exception("GANACHE_URL and DEPLOYER_PRIVATE_KEY must be set in .env file")

    # Connect to Ganache
    w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

    if not w3.is_connected():
        raise Exception("Failed to connect to Ganache. Make sure it's running on the specified port.")

    print(f"✅ Connected to Ganache at {GANACHE_URL}")
    print(f"Chain ID: {w3.eth.chain_id}")

    # Set up deployer account
    deployer_account = w3.eth.account.from_key(DEPLOYER_PRIVATE_KEY)
    w3.eth.default_account = deployer_account.address
    
    print(f"Deployer address: {deployer_account.address}")
    print(f"Deployer balance: {w3.from_wei(w3.eth.get_balance(deployer_account.address), 'ether')} ETH")

    # Load contract artifact
    contract_artifact_path = os.path.join(
        os.path.dirname(__file__),
        "contracts/artifacts/contracts/DocumentVault.sol/DocumentVault.json"
    )

    if not os.path.exists(contract_artifact_path):
        raise Exception(f"Contract artifact not found at {contract_artifact_path}. Please compile the contract first.")

    with open(contract_artifact_path) as f:
        contract_json = json.load(f)
        contract_abi = contract_json["abi"]
        contract_bytecode = contract_json["bytecode"]

    # Deploy the contract
    DocumentVault = w3.eth.contract(abi=contract_abi, bytecode=contract_bytecode)

    # Get the nonce
    nonce = w3.eth.get_transaction_count(deployer_account.address)

    # Build the transaction
    transaction = DocumentVault.constructor().build_transaction({
        'from': deployer_account.address,
        'nonce': nonce,
        'gas': 3000000,
        'gasPrice': w3.to_wei('20', 'gwei')
    })

    # Sign the transaction
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=DEPLOYER_PRIVATE_KEY)

    # Send the transaction
    print("Deploying contract...")
    tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
    
    # Wait for the transaction receipt
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    contract_address = tx_receipt.contractAddress
    print(f"✅ Contract deployed successfully!")
    print(f"Contract address: {contract_address}")
    print(f"Transaction hash: {tx_hash.hex()}")
    print(f"Gas used: {tx_receipt.gasUsed}")

    # Save contract info for the backend
    contract_info = {
        "address": contract_address,
        "abi": contract_abi,
        "transaction_hash": tx_hash.hex(),
        "block_number": tx_receipt.blockNumber
    }

    # Save to backend/app directory
    output_path = os.path.join(os.path.dirname(__file__), "backend/app/deployed_contract.json")
    with open(output_path, 'w') as f:
        json.dump(contract_info, f, indent=2)
    
    print(f"Contract info saved to: {output_path}")
    return contract_address

if __name__ == "__main__":
    try:
        contract_address = deploy_contract()
        print(f"\n🎉 Deployment completed successfully!")
        print(f"Contract deployed at: {contract_address}")
    except Exception as e:
        print(f"❌ Deployment failed: {e}")
        exit(1)
