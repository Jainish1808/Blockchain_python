import hashlib
import json
import secrets
import time
import sqlite3
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends, Query
from fastapi.security import OAuth2PasswordBearer
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from starlette.middleware.cors import CORSMiddleware
import os
from eth_account.messages import encode_defunct
import jwt
from web3 import Web3
import base64

from .core.config import contract_instance, w3, JWT_SECRET
from .services.gemini_scan import get_metadata_from_gemini
from .services.encrypt import encrypt_data, decrypt_data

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
UPLOADS_DIR = os.path.join(os.path.dirname(__file__), "uploads")

# Create uploads directory
os.makedirs(UPLOADS_DIR, exist_ok=True)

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
            # Nonces table for authentication
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS nonces (
                    address TEXT PRIMARY KEY,
                    nonce TEXT NOT NULL,
                    created_at INTEGER NOT NULL
                )
                """
            )
            
            # Files table for storing uploaded file information
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS uploaded_files (
                    id INTEGER PRIMARY KEY,
                    file_hash TEXT UNIQUE NOT NULL,
                    original_filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    content_type TEXT,
                    file_size INTEGER,
                    uploaded_by TEXT NOT NULL,
                    decrypted_metadata TEXT,
                    blockchain_tx_hash TEXT,
                    blockchain_block_number INTEGER,
                    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
        print(f"Processing file: {file.filename}, size: {len(content)} bytes, hash: {file_hash}")
        
        # 1. Get metadata from Gemini
        metadata_str = await get_metadata_from_gemini(content, file.content_type)
        print(f"Raw Gemini metadata length: {len(metadata_str)} characters")
        
        # Parse and limit metadata size to prevent gas issues
        try:
            import json
            metadata_obj = json.loads(metadata_str)
            
            # Create a limited version of metadata to fit blockchain constraints
            limited_metadata = {
                "title": metadata_obj.get("title", "Unknown")[:100] if metadata_obj.get("title") else "Unknown",
                "author": metadata_obj.get("author", "Unknown")[:50] if metadata_obj.get("author") else "Unknown",
                "creation_date": metadata_obj.get("creation_date", "Unknown")[:20] if metadata_obj.get("creation_date") else "Unknown",
                "summary": metadata_obj.get("summary", "No summary")[:200] if metadata_obj.get("summary") else "No summary",
                "keywords": metadata_obj.get("keywords", [])[:5] if isinstance(metadata_obj.get("keywords"), list) else ["document"],
                "file_type": file.content_type,
                "file_size": len(content)
            }
            
            limited_metadata_str = json.dumps(limited_metadata)
            print(f"Limited metadata length: {len(limited_metadata_str)} characters")
            print(f"Limited metadata: {limited_metadata_str}")
            
        except (json.JSONDecodeError, Exception) as e:
            print(f"Error parsing Gemini metadata, using fallback: {e}")
            # Fallback to simple metadata
            limited_metadata_str = json.dumps({
                "title": file.filename or "Unknown Document",
                "author": "Unknown",
                "creation_date": "Unknown",
                "summary": "Document processed via blockchain storage",
                "keywords": ["document"],
                "file_type": file.content_type,
                "file_size": len(content)
            })
        
        # 2. Encrypt metadata
        try:
            encrypted_metadata = encrypt_data(public_key, limited_metadata_str.encode('utf-8'))
            print(f"Encrypted limited metadata size: {len(encrypted_metadata)} bytes")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Encryption failed: {str(e)}. Please provide a valid public key.")
        
        # 3. Store on blockchain
        if not contract_instance:
            raise HTTPException(status_code=500, detail="Contract not deployed or configured.")

        try:
            # Since we're using a service account to send transactions,
            # we need to modify the metadata to include the actual user's address
            # Create a metadata object that includes the user info
            metadata_with_owner = {
                "original_metadata": limited_metadata_str,  # Use limited metadata
                "actual_owner": current_user,
                "uploaded_by_service": True
            }
            metadata_str_with_owner = json.dumps(metadata_with_owner)
            print(f"Final metadata with owner length: {len(metadata_str_with_owner)} characters")
            
            # Re-encrypt the metadata with owner info
            try:
                encrypted_metadata = encrypt_data(public_key, metadata_str_with_owner.encode('utf-8'))
                print(f"Encrypted metadata size: {len(encrypted_metadata)} bytes")
                print(f"Metadata preview: {metadata_str_with_owner[:200]}...")
                
                # Check if metadata is still too large (more conservative limit)
                if len(encrypted_metadata) > 1000:  # 1KB limit for safety
                    print(f"Warning: Large metadata size {len(encrypted_metadata)} bytes, creating minimal version")
                    # Create minimal metadata for blockchain storage
                    minimal_metadata = {
                        "original_metadata": json.dumps({
                            "title": file.filename or "Document",
                            "file_type": file.content_type,
                            "file_size": len(content)
                        }),
                        "actual_owner": current_user,
                        "uploaded_by_service": True
                    }
                    metadata_str_with_owner = json.dumps(minimal_metadata)
                    encrypted_metadata = encrypt_data(public_key, metadata_str_with_owner.encode('utf-8'))
                    print(f"Using minimal metadata, new size: {len(encrypted_metadata)} bytes")
                    
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Encryption failed: {str(e)}. Please provide a valid public key.")
            
            # Use the deployer account for blockchain transactions
            # In a production system, you might want to use a service account
            deployer_private_key = os.getenv("DEPLOYER_PRIVATE_KEY")
            if not deployer_private_key:
                raise HTTPException(status_code=500, detail="Deployer private key not configured")
            
            # Get the deployer account
            deployer_account = w3.eth.account.from_key(deployer_private_key)
            
            # Build the transaction
            # Convert encrypted metadata to hex string for blockchain storage
            try:
                encrypted_metadata_hex = encrypted_metadata.hex()
                print(f"Encrypted metadata hex length: {len(encrypted_metadata_hex)} characters")
                print(f"Hex preview: {encrypted_metadata_hex[:100]}...")
            except Exception as e:
                print(f"❌ Error converting metadata to hex: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to process encrypted metadata: {str(e)}")
            
            function_call = contract_instance.functions.addDocument(
                encrypted_metadata_hex, 
                bytes.fromhex(file_hash)
            )
            
            # Get the current nonce for the deployer account
            nonce = w3.eth.get_transaction_count(deployer_account.address)
            
            # First estimate gas to see what we actually need
            try:
                estimated_gas = function_call.estimate_gas({'from': deployer_account.address})
                print(f"Estimated gas needed: {estimated_gas}")
                
                # Use estimated gas + 50% buffer, but cap at reasonable limit
                gas_limit = min(int(estimated_gas * 1.5), 5000000)  # Max 5M gas
                print(f"Using gas limit: {gas_limit} (estimated: {estimated_gas})")
                
            except Exception as gas_err:
                print(f"Gas estimation failed: {gas_err}, using conservative limit")
                gas_limit = 2000000  # 2M gas fallback
            
            # Build the transaction
            transaction = function_call.build_transaction({
                'from': deployer_account.address,
                'nonce': nonce,
                'gas': gas_limit,
                'gasPrice': w3.eth.gas_price,
            })
            
            # Sign the transaction
            signed_txn = w3.eth.account.sign_transaction(transaction, deployer_private_key)
            
            # Send the transaction
            # For Web3.py v7+, use 'raw_transaction' attribute
            tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            
            receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
            
            # Save file locally for display purposes
            file_path = None
            try:
                file_extension = os.path.splitext(file.filename)[1] if file.filename else ""
                safe_filename = f"{file_hash}{file_extension}"
                file_path = os.path.join(UPLOADS_DIR, safe_filename)
                
                # Save the file
                with open(file_path, "wb") as f:
                    f.write(content)
                print(f"File saved to: {file_path}")
                
                # Store file information in database
                with get_db_conn() as conn:
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO uploaded_files 
                        (file_hash, original_filename, file_path, content_type, file_size, 
                         uploaded_by, decrypted_metadata, blockchain_tx_hash, blockchain_block_number)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (file_hash, file.filename, file_path, file.content_type, len(content),
                         current_user, limited_metadata_str, tx_hash.hex(), receipt.blockNumber)
                    )
                print(f"File information stored in database")
                
            except Exception as save_err:
                print(f"Warning: Could not save file locally: {save_err}")
                # Don't fail the upload if file saving fails
            
            return {
                "message": "Document uploaded successfully",
                "transaction_hash": tx_hash.hex(),
                "block_number": receipt.blockNumber,
                "file_hash": file_hash,
                "gas_used": receipt.gasUsed
            }
        except Exception as e:
            print(f"❌ Blockchain transaction error details:")
            print(f"   Error type: {type(e).__name__}")
            print(f"   Error message: {str(e)}")
            print(f"   Gas limit used: {gas_limit}")
            print(f"   Deployer address: {deployer_account.address}")
            print(f"   Deployer balance: {w3.from_wei(w3.eth.get_balance(deployer_account.address), 'ether')} ETH")
            
            # Check if it's a gas issue specifically
            error_str = str(e).lower()
            if "out of gas" in error_str:
                raise HTTPException(status_code=500, detail=f"Transaction failed due to insufficient gas. Used limit: {gas_limit}")
            elif "insufficient funds" in error_str:
                raise HTTPException(status_code=500, detail="Insufficient ETH balance for gas fees")
            elif "nonce" in error_str:
                raise HTTPException(status_code=500, detail="Transaction nonce error - please try again")
            else:
                raise HTTPException(status_code=500, detail=f"Blockchain transaction failed: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.get("/debug/my-docs")
async def debug_my_documents(current_user: str = Depends(get_current_user)):
    """Debug endpoint to check document data structure"""
    try:
        with get_db_conn() as conn:
            cursor = conn.execute(
                """
                SELECT file_hash, original_filename, content_type, file_size, 
                       decrypted_metadata, blockchain_tx_hash, blockchain_block_number,
                       uploaded_at
                FROM uploaded_files 
                WHERE uploaded_by = ?
                ORDER BY uploaded_at DESC
                """,
                (current_user,)
            )
            results = cursor.fetchall()
        
        print(f"Debug: Found {len(results)} documents for user {current_user}")
        
        documents = []
        for row in results:
            try:
                # Parse the decrypted metadata
                metadata = json.loads(row[4]) if row[4] else {}
                print(f"Debug: Metadata for {row[0]}: {metadata}")
                
                doc = {
                    "file_hash": row[0],
                    "original_filename": row[1],
                    "content_type": row[2],
                    "file_size": row[3],
                    "metadata": metadata,
                    "blockchain_tx_hash": row[5],
                    "blockchain_block_number": row[6],
                    "uploaded_at": row[7],
                    "file_url": f"/file/{row[0]}",
                    "is_image": row[2].startswith("image/") if row[2] else False
                }
                documents.append(doc)
                print(f"Debug: Created doc object: {doc}")
            except Exception as e:
                print(f"Error processing document {row[0]}: {e}")
                continue
        
        return {
            "count": len(documents),
            "user": current_user,
            "documents": documents
        }
        
    except Exception as e:
        print(f"Error in debug_my_documents: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch documents: {str(e)}")

@app.get("/file/{file_hash}")
async def get_file(file_hash: str, current_user: str = Depends(get_current_user)):
    """Serve uploaded files to authenticated users"""
    try:
        with get_db_conn() as conn:
            cursor = conn.execute(
                "SELECT file_path, original_filename, content_type FROM uploaded_files WHERE file_hash = ? AND uploaded_by = ?",
                (file_hash, current_user)
            )
            result = cursor.fetchone()
            
        if not result:
            raise HTTPException(status_code=404, detail="File not found or access denied")
        
        file_path, original_filename, content_type = result
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found on disk")
        
        return FileResponse(
            path=file_path,
            filename=original_filename,
            media_type=content_type
        )
        
    except Exception as e:
        print(f"Error serving file: {e}")
        raise HTTPException(status_code=500, detail="Failed to serve file")

@app.get("/public-file/{file_hash}")
async def get_public_file(file_hash: str, token: str = Query(...)):
    """Serve uploaded files with token authentication for public access (like img src)"""
    try:
        # Verify the token
        try:
            payload = decode_jwt(token)
            current_user = payload.get("publicAddress")
            if not current_user:
                raise HTTPException(status_code=401, detail="Invalid token")
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        with get_db_conn() as conn:
            cursor = conn.execute(
                "SELECT file_path, original_filename, content_type FROM uploaded_files WHERE file_hash = ? AND uploaded_by = ?",
                (file_hash, current_user)
            )
            result = cursor.fetchone()
            
        if not result:
            raise HTTPException(status_code=404, detail="File not found or access denied")
        
        file_path, original_filename, content_type = result
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found on disk")
        
        return FileResponse(
            path=file_path,
            filename=original_filename,
            media_type=content_type
        )
        
    except Exception as e:
        print(f"Error serving public file: {e}")
        raise HTTPException(status_code=500, detail="Failed to serve file")

@app.get("/my-docs")
async def get_my_documents(current_user: str = Depends(get_current_user)):
    """Get user's uploaded documents with rich metadata"""
    try:
        # Create a token for this user for public file access
        token = create_jwt({"publicAddress": current_user, "iat": int(time.time())})
        
        with get_db_conn() as conn:
            cursor = conn.execute(
                """
                SELECT file_hash, original_filename, content_type, file_size, 
                       decrypted_metadata, blockchain_tx_hash, blockchain_block_number,
                       uploaded_at
                FROM uploaded_files 
                WHERE uploaded_by = ?
                ORDER BY uploaded_at DESC
                """,
                (current_user,)
            )
            results = cursor.fetchall()
        
        documents = []
        for row in results:
            try:
                # Parse the decrypted metadata
                metadata = json.loads(row[4]) if row[4] else {}
                
                documents.append({
                    "file_hash": row[0],
                    "original_filename": row[1],
                    "content_type": row[2],
                    "file_size": row[3],
                    "metadata": metadata,
                    "blockchain_tx_hash": row[5],
                    "blockchain_block_number": row[6],
                    "uploaded_at": row[7],
                    "file_url": f"/file/{row[0]}",
                    "public_file_url": f"/public-file/{row[0]}?token={token}",
                    "is_image": row[2].startswith("image/") if row[2] else False
                })
            except Exception as e:
                print(f"Error processing document {row[0]}: {e}")
                continue
        
        return documents
        
    except Exception as e:
        print(f"Error in get_my_documents: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch documents: {str(e)}")

@app.get("/my-docs-legacy", response_model=list[DocumentResponse])
async def get_my_documents_legacy(current_user: str = Depends(get_current_user)):
    """Legacy endpoint for blockchain-only document retrieval"""
    if not contract_instance:
        raise HTTPException(status_code=500, detail="Contract not deployed or configured.")
    try:
        # Get all document hashes since we can't filter by owner on-chain anymore
        all_hashes = contract_instance.functions.getDocumentHashes().call()
        
        # Filter documents that belong to the current user
        docs = []
        for file_hash in all_hashes:
            try:
                _owner, encrypted_metadata, _ts = contract_instance.functions.getDocument(file_hash).call()
                
                # For now, return all documents since we can't decrypt without the private key
                # In production, you'd decrypt the metadata and check the actual_owner field
                docs.append({
                    "file_hash": file_hash.hex(),
                    "encrypted_metadata": encrypted_metadata,
                    "owner": current_user,  # Use the authenticated user as owner
                    "timestamp": _ts
                })
            except Exception as e:
                # Skip documents that can't be retrieved
                print(f"Warning: Could not retrieve document {file_hash.hex()}: {e}")
                continue
        
        return docs
    except Exception as e:
        print(f"Error in get_my_documents_legacy: {e}")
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
