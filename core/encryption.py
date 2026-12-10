import base64
import hashlib
from django.conf import settings

try:
    from cryptography.fernet import Fernet, InvalidToken
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False

def _get_fernet():
    if not HAS_CRYPTO:
        return None
    raw_key = getattr(settings, "FIELD_ENCRYPTION_KEY", settings.SECRET_KEY).encode("utf-8")
    digest = hashlib.sha256(raw_key).digest()
    return Fernet(base64.urlsafe_b64encode(digest))

def encrypt_text(plain_text: str) -> str:
    if not plain_text:
        return plain_text
    fernet = _get_fernet()
    if fernet:
        return "enc::" + fernet.encrypt(plain_text.encode("utf-8")).decode("utf-8")
    return plain_text

def decrypt_text(cipher_text: str) -> str:
    if not cipher_text or not cipher_text.startswith("enc::"):
        return cipher_text
    fernet = _get_fernet()
    if fernet:
        try:
            token = cipher_text[5:].encode("utf-8")
            return fernet.decrypt(token).decode("utf-8")
        except Exception:
            return "[Encrypted Data]"
    return cipher_text
