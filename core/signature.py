import hmac, hashlib

# Simple HMAC-based signature demo. Not secure for production.

def sign_message(key: bytes, message: bytes) -> str:
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def verify_message(key: bytes, message: bytes, sig_hex: str) -> bool:
    expected = hmac.new(key, message, hashlib.sha256).hexdigest()
    # Use hmac.compare_digest to avoid timing attacks
    return hmac.compare_digest(expected, sig_hex)
