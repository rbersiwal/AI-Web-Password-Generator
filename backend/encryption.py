import os

from cryptography.fernet import Fernet


def _fernet(key):
    key = key or os.getenv("FERNET_KEY", "")
    if not key:
        raise ValueError("Set FERNET_KEY in your .env file. Generate one with: python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\"")
    return Fernet(key.encode() if isinstance(key, str) else key)

def encrypt_text(value, key=""):
    return _fernet(key).encrypt(value.encode()).decode()

def decrypt_text(value, key=""):
    return _fernet(key).decrypt(value.encode()).decode()
