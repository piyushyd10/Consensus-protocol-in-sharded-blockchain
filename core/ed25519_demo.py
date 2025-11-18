import nacl.signing
import nacl.encoding

# Generate a new keypair
def generate_keypair():
    sk = nacl.signing.SigningKey.generate()
    pk = sk.verify_key
    return sk.encode(encoder=nacl.encoding.HexEncoder).decode(), pk.encode(encoder=nacl.encoding.HexEncoder).decode()

# Sign a message with a hex private key
def sign_message(private_key_hex, message: bytes) -> str:
    sk = nacl.signing.SigningKey(private_key_hex, encoder=nacl.encoding.HexEncoder)
    signed = sk.sign(message)
    return signed.signature.hex()

# Verify a signature with a hex public key
def verify_message(public_key_hex, message: bytes, signature_hex: str) -> bool:
    pk = nacl.signing.VerifyKey(public_key_hex, encoder=nacl.encoding.HexEncoder)
    try:
        pk.verify(message, bytes.fromhex(signature_hex))
        return True
    except Exception:
        return False
