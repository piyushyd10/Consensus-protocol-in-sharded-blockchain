from core.block import Block
from core.transaction import Transaction
from core.validation import validate_block_transactions
from core.transaction import Transaction

class ShardChain:
    def __init__(self, shard_id):
        self.shard_id = shard_id
        self.chain = [self.genesis_block()]

    def genesis_block(self):
        return Block(0, [Transaction(sender=f'Shard {self.shard_id} Genesis', recipient=None, amount=None, timestamp=None)], '0')

    def add_block(self, transactions):
        ok, err = validate_block_transactions(transactions)
        if not ok:
            raise ValueError(f'Block contains invalid transactions: {err}')
        prev = self.chain[-1]
        new_block = Block(len(self.chain), transactions, prev.hash)
        self.chain.append(new_block)

class BeaconChain:
    def __init__(self, num_shards):
        self.chain = [self.genesis_block()]
        self.shards = [ShardChain(i) for i in range(num_shards)]

    def genesis_block(self):
        return Block(0, [Transaction(sender='Beacon Genesis', recipient=None, amount=None, timestamp=None)], '0')

    def add_block(self, transactions):
        ok, err = validate_block_transactions(transactions)
        if not ok:
            raise ValueError(f'Block contains invalid transactions: {err}')
        prev = self.chain[-1]
        new_block = Block(len(self.chain), transactions, prev.hash)
        self.chain.append(new_block)

    def add_shard_block(self, shard_id, transactions):
        self.shards[shard_id].add_block(transactions)
