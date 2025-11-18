from core.ed25519_demo import generate_keypair, sign_message, verify_message
from core.transaction import Transaction

# Generate keypair
sk_hex, pk_hex = generate_keypair()

# Create a transaction
sender = 'UserA'
recipient = 'UserB'
amount = 10
nonce = 1

# Transaction with public key and nonce
transaction = Transaction(sender=sender, recipient=recipient, amount=amount, public_key=pk_hex, nonce=nonce)

# Sign transaction
transaction.sign(sk_hex)

# Verify transaction
assert transaction.verify(), 'Ed25519 signature verification failed!'
print('Ed25519 sign/verify test passed.')
