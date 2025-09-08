import json
import os
from web3 import Web3
from dotenv import load_dotenv

def deploy():
    load_dotenv()

    # Ganache RPC server URL
    GANACHE_URL = os.getenv("GANACHE_URL")
    # Private key of a funded account from Ganache
    DEPLOYER_PRIVATE_KEY = os.getenv("DEPLOYER_PRIVATE_KEY")

    if not GANACHE_URL or not DEPLOYER_PRIVATE_KEY:
        raise Exception("GANACHE_URL and DEPLOYER_PRIVATE_KEY must be set in .env file")

    # Connect to Ganache
    w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

    if not w3.is_connected():
        raise Exception("Failed to connect to Ganache")

    # Set the deployer account
    deployer_account = w3.eth.account.from_key(DEPLOYER_PRIVATE_KEY)
    w3.eth.default_account = deployer_account.address

    # Path to the contract JSON artifact
    contract_artifact_path = os.path.join(
        os.path.dirname(__file__),
        "../../contracts/artifacts/contracts/DocumentVault.sol/DocumentVault.json"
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
        'gas': 2000000,
        'gasPrice': w3.eth.gas_price
    })

    # Sign the transaction
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=DEPLOYER_PRIVATE_KEY)

    # Send the transaction
    txn_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
    print(f"Transaction hash: {txn_hash.hex()}")

    # Wait for the transaction to be mined
    txn_receipt = w3.eth.wait_for_transaction_receipt(txn_hash)
    print(f"Contract deployed at: {txn_receipt.contractAddress}")

    # Save the contract address and ABI to a file
    deployed_contract_info = {
        "address": txn_receipt.contractAddress,
        "abi": contract_abi
    }
    
    deployed_contract_path = os.path.join(
        os.path.dirname(__file__),
        "../app/deployed_contract.json"
    )

    with open(deployed_contract_path, 'w') as f:
        json.dump(deployed_contract_info, f, indent=4)

    print(f"Contract info saved to {deployed_contract_path}")

if __name__ == "__main__":
    deploy()
