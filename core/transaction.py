import time
from core.ed25519_demo import sign_message, verify_message

class Transaction:
    def __init__(self, sender, recipient, amount, public_key=None, nonce=None, timestamp=None, signature=None, cross_shard=False, receipt_id=None):
        self.sender = sender
        self.recipient = recipient
        self.amount = amount
        self.public_key = public_key
        self.nonce = nonce
        self.timestamp = timestamp or time.time()
        self.signature = signature
        self.cross_shard = cross_shard
        self.receipt_id = receipt_id

    def to_dict(self):
        return {
            'sender': self.sender,
            'recipient': self.recipient,
            'amount': self.amount,
            'public_key': self.public_key,
            'nonce': self.nonce,
            'timestamp': self.timestamp,
            'signature': self.signature,
            'cross_shard': self.cross_shard,
            'receipt_id': self.receipt_id
        }


    def __repr__(self):
        return f"Transaction({self.sender} -> {self.recipient}: {self.amount}, nonce={self.nonce}, cross_shard={self.cross_shard}, receipt_id={self.receipt_id})\n"

    def sign(self, private_key_hex):
        msg = f"{self.sender}|{self.recipient}|{self.amount}|{self.public_key}|{self.nonce}|{self.timestamp}".encode()
        self.signature = sign_message(private_key_hex, msg)
        return self.signature

    def verify(self):
        if not self.signature or not self.public_key:
            return False
        msg = f"{self.sender}|{self.recipient}|{self.amount}|{self.public_key}|{self.nonce}|{self.timestamp}".encode()
        return verify_message(self.public_key, msg, self.signature)

    def sign(self, key: bytes):
        # create a deterministic message from the transaction fields
        msg = f"{self.sender}|{self.recipient}|{self.amount}|{self.timestamp}".encode()
        self.signature = sign_message(key, msg)
        return self.signature

    def verify(self, key: bytes) -> bool:
        if not self.signature:
            return False
        msg = f"{self.sender}|{self.recipient}|{self.amount}|{self.timestamp}".encode()
        return verify_message(key, msg, self.signature)