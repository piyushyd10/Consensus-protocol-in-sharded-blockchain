from core.block import Block
from core.transaction import Transaction
from core.validation import validate_block_transactions
from core.consensus import ConsensusManager

class ShardChain:
    def __init__(self, shard_id, committee):
        self.shard_id = shard_id
        self.chain = [self.genesis_block()]
        self.committee = committee

    def genesis_block(self):
        return Block(0, [Transaction(sender=f'Shard {self.shard_id} Genesis', recipient=None, amount=None, timestamp=None)], '0', epoch=0)

    def add_block(self, transactions, state, epoch):
        ok, err = validate_block_transactions(transactions, state)
        if not ok:
            raise ValueError(f'Block contains invalid transactions: {err}')
        prev = self.chain[-1]
        new_block = Block(len(self.chain), transactions, prev.hash, epoch=epoch)
        # Committee consensus required
        if not self.committee.propose_block(new_block):
            raise ValueError('Block proposal rejected by committee consensus')
        self.chain.append(new_block)

class BeaconChain:
    def __init__(self, num_shards, consensus_mgr):
        self.chain = [self.genesis_block()]
        self.consensus_mgr = consensus_mgr
        self.shards = [ShardChain(i, consensus_mgr.get_committee(i)) for i in range(num_shards)]

    def genesis_block(self):
        return Block(0, [Transaction(sender='Beacon Genesis', recipient=None, amount=None, timestamp=None)], '0', epoch=0)

    def add_block(self, transactions, state, epoch):
        ok, err = validate_block_transactions(transactions, state)
        if not ok:
            raise ValueError(f'Block contains invalid transactions: {err}')
        prev = self.chain[-1]
        new_block = Block(len(self.chain), transactions, prev.hash, epoch=epoch)
        # Beacon committee consensus (use committee 0 for demo)
        if not self.consensus_mgr.get_committee(0).propose_block(new_block):
            raise ValueError('Beacon block proposal rejected by committee consensus')
        self.chain.append(new_block)

    def add_shard_block(self, shard_id, transactions, state, epoch):
        self.shards[shard_id].add_block(transactions, state, epoch)
