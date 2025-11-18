import hashlib, json, time
from core.transaction import Transaction


class Block:
    def __init__(self, index, transactions, prev_hash, epoch=None):
        self.index = index
        self.timestamp = time.time()
        self.transactions = self._normalize_transactions(transactions)
        self.prev_hash = prev_hash
        self.epoch = epoch
        self.hash = self.calc_hash()

    def _normalize_transactions(self, transactions):
        if transactions is None:
            return []
        normalized = []
        for t in transactions:
            if isinstance(t, Transaction):
                normalized.append(t)
            elif isinstance(t, dict):
                tx = Transaction(
                    sender=t.get('sender'),
                    recipient=t.get('recipient'),
                    amount=t.get('amount'),
                    timestamp=t.get('timestamp'),
                    signature=t.get('signature')
                )
                normalized.append(tx)
            else:
                # treat plain strings or other types as a simple payload
                normalized.append(Transaction(sender=str(t), recipient=None, amount=None))
        return normalized

    def calc_hash(self):
        tx_list = [t.to_dict() for t in self.transactions]
        block_string = json.dumps({
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': tx_list,
            'prev_hash': self.prev_hash,
            'epoch': self.epoch
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.genesis_block()]

    def genesis_block(self):
        return Block(0, [{'sender': None, 'recipient': None, 'amount': None, 'timestamp': None}], '0', epoch=0)

    def add_block(self, transactions, epoch):
        prev = self.chain[-1]
        new_block = Block(len(self.chain), transactions, prev.hash, epoch=epoch)
        self.chain.append(new_block)

