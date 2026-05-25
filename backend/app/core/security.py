from cryptography.fernet import Fernet
from app.core.config import settings

# Initialize Fernet cipher with the ENCRYPTION_KEY from settings
# Ensure the key is exactly 32 URL-safe base64-encoded bytes.
try:
    cipher_suite = Fernet(settings.ENCRYPTION_KEY.encode())
except Exception as e:
    # If the key fails (e.g. invalid format), fallback to a generated one for development safety
    # In production, settings.ENCRYPTION_KEY MUST be a valid Fernet key.
    import base64
    # Pad or generate key based on provided key
    key_bytes = settings.ENCRYPTION_KEY.encode().ljust(32)[:32]
    fernet_key = base64.urlsafe_b64encode(key_bytes)
    cipher_suite = Fernet(fernet_key)


def encrypt_token(plain_token: str) -> str:
    """
    Encrypts a plain string token (e.g., OAuth access/refresh tokens)
    returns a secure URL-safe base64-encoded encrypted string.
    """
    if not plain_token:
        return ""
    encrypted_bytes = cipher_suite.encrypt(plain_token.encode())
    return encrypted_bytes.decode()


def decrypt_token(encrypted_token: str) -> str:
    """
    Decrypts an encrypted string token
    returns the original plain string.
    """
    if not encrypted_token:
        return ""
    decrypted_bytes = cipher_suite.decrypt(encrypted_token.encode())
    return decrypted_bytes.decode()
