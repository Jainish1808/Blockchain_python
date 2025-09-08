import os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
print(f"Trying to connect to Ganache at: {GANACHE_URL}")

w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

if w3.is_connected():
    print("✅ Successfully connected to Ganache!")
    print(f"Chain ID: {w3.eth.chain_id}")
    print(f"Latest block: {w3.eth.block_number}")
    accounts = w3.eth.accounts
    print(f"Available accounts: {len(accounts)}")
    print(f"First account: {accounts[0] if accounts else 'None'}")
else:
    print("❌ Failed to connect to Ganache!")
    print("Make sure Ganache is running on the specified port.")
