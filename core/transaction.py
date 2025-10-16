import time
from core.signature import sign_message, verify_message

class Transaction:
    def __init__(self, sender, recipient, amount, timestamp=None, signature=None):
        self.sender = sender
        self.recipient = recipient
        self.amount = amount
        self.timestamp = timestamp or time.time()
        self.signature = signature

    def to_dict(self):
        return {
            'sender': self.sender,
            'recipient': self.recipient,
            'amount': self.amount,
            'timestamp': self.timestamp,
            'signature': self.signature
        }

    def __repr__(self):
        return f"Transaction({self.sender} -> {self.recipient}: {self.amount})\n"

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