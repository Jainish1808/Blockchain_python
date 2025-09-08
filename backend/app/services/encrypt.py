import hashlib
from cryptography.fernet import Fernet
import base64

def encrypt_data(key_material: str, data: bytes) -> bytes:
    """
    Encrypts data using Fernet symmetric encryption with a key derived from the provided material.
    This is more reliable than ECIES for this use case.
    """
    try:
        # Create a consistent 32-byte key from the key material
        key_bytes = hashlib.sha256(key_material.encode()).digest()
        
        # Fernet requires a base64-encoded 32-byte key
        fernet_key = base64.urlsafe_b64encode(key_bytes)
        fernet = Fernet(fernet_key)
        
        # Encrypt the data
        encrypted_data = fernet.encrypt(data)
        return encrypted_data
        
    except Exception as e:
        print(f"Encryption error: {e}")
        raise ValueError(f"Encryption failed: {str(e)}")

def decrypt_data(key_material: str, encrypted_data: bytes) -> bytes:
    """
    Decrypts data using Fernet symmetric encryption.
    """
    try:
        # Create the same key from the key material
        key_bytes = hashlib.sha256(key_material.encode()).digest()
        fernet_key = base64.urlsafe_b64encode(key_bytes)
        fernet = Fernet(fernet_key)
        
        # Decrypt the data
        decrypted_data = fernet.decrypt(encrypted_data)
        return decrypted_data
        
    except Exception as e:
        print(f"Decryption error: {e}")
        raise ValueError(f"Decryption failed: {str(e)}")
