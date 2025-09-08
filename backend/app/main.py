import hashlib
import json
import secrets
import time
import sqlite3
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from starlette.middleware.cors import CORSMiddleware
import os
from eth_account.messages import encode_defunct
import jwt
from web3 import Web3

from .core.config import contract_instance, w3, JWT_SECRET
from .services.gemini_scan import get_metadata_from_gemini
from .services.encrypt import encrypt_data

app = FastAPI()

# CORS middleware for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# --- Nonce Database Store (Stateless Connection Model) ---
NONCE_TTL_SECONDS = 5 * 60  # 5 minutes
DB_PATH = os.path.join(os.path.dirname(__file__), "nonces.db")

def get_db_conn():
    """Creates a new database connection for each call."""
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.row_factory = sqlite3.Row
    return conn

@app.on_event("startup")
def on_startup():
    print("Initializing database schema...")
    try:
        with get_db_conn() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS nonces (
                    address TEXT PRIMARY KEY,
                    nonce TEXT NOT NULL,
                    created_at INTEGER NOT NULL
                )
                """
            )
        print("Database schema initialized.")
    except sqlite3.Error as e:
        print(f"FATAL: Could not initialize database: {e}")

@app.on_event("shutdown")
def on_shutdown():
    # No global connection to close as they are function-scoped now
    print("Application shutting down.")

def store_nonce(address: str, nonce: str):
    checksum_address = Web3.to_checksum_address(address)
    now = int(time.time())
    try:
        with get_db_conn() as conn:
            conn.execute(
                "REPLACE INTO nonces(address, nonce, created_at) VALUES (?,?,?)",
                (checksum_address, nonce, now)
            )
        print(f"SUCCESS: Stored nonce for {checksum_address}")
    except sqlite3.Error as e:
        print(f"ERROR storing nonce for {checksum_address}: {e}")

def fetch_nonce(address: str):
    checksum_address = Web3.to_checksum_address(address)
    now = int(time.time())
    cutoff = now - NONCE_TTL_SECONDS
    
    try:
        with get_db_conn() as conn:
            # First, cleanup expired nonces.
            res = conn.execute("DELETE FROM nonces WHERE created_at < ?", (cutoff,))
            if res.rowcount > 0:
                print(f"Cleaned up {res.rowcount} expired nonces.")
            
            # Then, fetch the nonce
            cur = conn.execute("SELECT nonce FROM nonces WHERE address = ?", (checksum_address,))
            row = cur.fetchone()
            
            if row:
                nonce = row["nonce"]
                print(f"SUCCESS: Fetched nonce for {checksum_address}")
                return nonce
            else:
                print(f"INFO: No active nonce found for {checksum_address} after cleanup.")
                return None
    except sqlite3.Error as e:
        print(f"ERROR fetching nonce for {checksum_address}: {e}")
        return None

def delete_nonce(address: str):
    checksum_address = Web3.to_checksum_address(address)
    try:
        with get_db_conn() as conn:
            conn.execute("DELETE FROM nonces WHERE address = ?", (checksum_address,))
        print(f"SUCCESS: Deleted nonce for {checksum_address}")
    except sqlite3.Error as e:
        print(f"ERROR deleting nonce for {checksum_address}: {e}")

# --- API Endpoints ---
@app.get("/vite.svg")
async def serve_vite_svg():
    vite_svg_path = os.path.join(os.path.dirname(__file__), "../../frontend/dist/vite.svg")
    if os.path.exists(vite_svg_path):
        return FileResponse(vite_svg_path)
    raise HTTPException(status_code=404, detail="File not found")

@app.get("/api/health")
async def health():
    return {"message": "Document Vault API is running", "docs": "/docs", "redoc": "/redoc"}

# Remove this duplicate route - it conflicts with the one at the end of the file

class NonceResponse(BaseModel):
    nonce: str

class LoginRequest(BaseModel):
    publicAddress: str
    signature: str

class TokenResponse(BaseModel):
    token: str
    
class DocumentResponse(BaseModel):
    file_hash: str
    encrypted_metadata: str
    owner: str
    timestamp: int

def create_jwt(data: dict) -> str:
    return jwt.encode(data, JWT_SECRET, algorithm="HS256")

def decode_jwt(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_jwt(token)
    return payload.get("publicAddress")

@app.get("/auth/nonce", response_model=NonceResponse)
async def get_nonce(publicAddress: str):
    nonce = secrets.token_hex(16)
    store_nonce(publicAddress, nonce)
    return {"nonce": nonce}

@app.post("/auth/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    public_address = request.publicAddress
    signature = request.signature
    
    print(f"--- Login attempt for address: {public_address} ---")
    
    nonce = fetch_nonce(public_address)
    if not nonce:
        print(f"FAIL: Nonce not found or expired for address: {public_address}")
        raise HTTPException(status_code=400, detail="Nonce not found or expired. Please try again.")

    message = encode_defunct(text=f"Signing a one-time nonce: {nonce}")
    
    try:
        signer_address = w3.eth.account.recover_message(message, signature=signature)
        print(f"Recovered signer address: {signer_address}")
        
        # Critical check: Compare checksummed addresses
        if Web3.to_checksum_address(signer_address) == Web3.to_checksum_address(public_address):
            print("SUCCESS: Signature verified.")
            delete_nonce(public_address) # Consume the nonce
            token = create_jwt({"publicAddress": public_address, "iat": int(time.time())})
            return {"token": token}
        else:
            print(f"FAIL: Signature address mismatch. Signer: {signer_address}, Provided: {public_address}")
            raise HTTPException(status_code=401, detail="Signature verification failed.")
    except Exception as e:
        print(f"FAIL: Error during signature verification: {str(e)}")
        raise HTTPException(status_code=500, detail=f"An error occurred during signature verification.")

@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...), 
    public_key: str = Form(...),
    current_user: str = Depends(get_current_user)
):
    try:
        content = await file.read()
        file_hash = hashlib.sha256(content).hexdigest()
        
        # 1. Get metadata from Gemini
        metadata_str = await get_metadata_from_gemini(content, file.content_type)
        
        # 2. Encrypt metadata
        try:
            encrypted_metadata = encrypt_data(public_key, metadata_str.encode('utf-8'))
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Encryption failed: {str(e)}. Please provide a valid public key.")
        
        # 3. Store on blockchain
        if not contract_instance:
            raise HTTPException(status_code=500, detail="Contract not deployed or configured.")

        try:
            tx_hash = contract_instance.functions.addDocument(
                encrypted_metadata.hex(), 
                bytes.fromhex(file_hash)
            ).transact({'from': current_user})
            
            receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
            
            return {
                "message": "Document uploaded successfully",
                "transaction_hash": tx_hash.hex(),
                "block_number": receipt.blockNumber,
                "file_hash": file_hash
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Blockchain transaction failed: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.get("/my-docs", response_model=list[DocumentResponse])
async def get_my_documents(current_user: str = Depends(get_current_user)):
    if not contract_instance:
        raise HTTPException(status_code=500, detail="Contract not deployed or configured.")
    try:
        hashes, metadatas = contract_instance.functions.getDocumentsByOwner(current_user).call()
        
        # We need to get the timestamp for each document separately.
        # This is not efficient, but it's a limitation of the current contract design.
        docs = []
        for i in range(len(hashes)):
            _owner, _meta, _ts = contract_instance.functions.getDocument(hashes[i]).call()
            docs.append({
                "file_hash": hashes[i].hex(),
                "encrypted_metadata": metadatas[i],
                "owner": _owner,
                "timestamp": _ts
            })
        return docs
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch documents: {str(e)}")

@app.post("/verify")
async def verify_document(file: UploadFile = File(...)):
    content = await file.read()
    file_hash = hashlib.sha256(content).hexdigest()
    
    if not contract_instance:
        raise HTTPException(status_code=500, detail="Contract not deployed or configured.")
        
    try:
        owner, encrypted_metadata, timestamp = contract_instance.functions.getDocument(bytes.fromhex(file_hash)).call()
        if timestamp > 0:
            return {
                "verified": True,
                "file_hash": file_hash,
                "owner": owner,
                "encrypted_metadata": encrypted_metadata,
                "timestamp": timestamp
            }
        else:
            return {"verified": False, "message": "Document not found on the blockchain."}
    except Exception as e:
        # This can happen if the hash is not found, but the contract currently doesn't distinguish
        # between "not found" and other errors. The require statement in the contract helps.
        return {"verified": False, "message": "Document not found or error during verification."}

@app.post("/remine")
async def remine_document(
    file: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):
    # The "remine" feature is for demonstrating tamper detection.
    # In a real scenario, this would involve re-calculating the hash and metadata
    # and updating the blockchain record if the user has the authority to do so.
    # For this project, we will just simulate the process.
    
    content = await file.read()
    original_hash = hashlib.sha256(content).hexdigest()
    
    # Simulate tampering by adding a byte to the content
    tampered_content = content + b'x'
    tampered_hash = hashlib.sha256(tampered_content).hexdigest()

    return {
        "original_hash": original_hash,
        "tampered_hash": tampered_hash,
        "message": "This endpoint demonstrates how tampering affects the file hash. The tampered hash will not be found on the blockchain."
    }

# --- Static Files and SPA Catch-all ---
# This section must be at the end of the file, after all API routes are defined.

# Path to the frontend build directory
frontend_dist_path = os.path.join(os.path.dirname(__file__), "../../frontend/dist")
assets_path = os.path.join(frontend_dist_path, "assets")

# 1. Mount the 'assets' directory to serve static assets like JS and CSS
if os.path.exists(assets_path):
    app.mount("/assets", StaticFiles(directory=assets_path), name="assets")

# 2. A catch-all route to serve the SPA's index.html for any other path.
#    This handles client-side routing (e.g., /upload, /verify).
@app.get("/{full_path:path}")
async def serve_frontend_app(full_path: str):
    # Skip API routes and static assets
    if (full_path.startswith("api/") or 
        full_path.startswith("assets/") or 
        full_path in ["docs", "redoc", "openapi.json", "vite.svg"]):
        raise HTTPException(status_code=404, detail="Not found")
    
    index_path = os.path.join(frontend_dist_path, "index.html")
    
    # We check for existence of index.html to avoid errors if frontend isn't built
    if not os.path.exists(index_path):
        raise HTTPException(status_code=500, detail="Frontend not built. Run 'npm run build' in the /frontend directory.")
        
    return FileResponse(index_path)
