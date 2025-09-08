import os
import json
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:8545")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
JWT_SECRET = os.getenv("JWT_SECRET", "a-very-secret-key")

w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

def get_contract_instance():
    """
    Returns a Web3 contract instance for the deployed DocumentVault contract.
    """
    contract_info_path = os.path.join(os.path.dirname(__file__), "../deployed_contract.json")
    
    if not os.path.exists(contract_info_path):
        # In a real application, you might want to wait for the file to be created
        # or handle this more gracefully.
        return None, None

    with open(contract_info_path) as f:
        contract_info = json.load(f)
        contract_address = contract_info["address"]
        contract_abi = contract_info["abi"]

    contract = w3.eth.contract(address=contract_address, abi=contract_abi)
    return contract, contract_address

contract_instance, contract_address = get_contract_instance()
