import random

class Committee:
    def __init__(self, members):
        self.members = members  # List of validator IDs

    def propose_block(self, block):
        # Simulate BFT consensus: propose, vote, commit
        # 1. Propose: leader proposes block (pick first member as leader)
        leader = self.members[0] if self.members else None
        proposal = block
        # 2. Vote: each member votes (simulate honest majority)
        votes = []
        for member in self.members:
            # For demo, honest members always vote True, 1/3 are faulty and vote False
            if self.members.index(member) < (2 * len(self.members)) // 3:
                votes.append(True)
            else:
                votes.append(False)
        # 3. Commit: block is committed if >=2/3 votes are True
        if votes.count(True) >= (2 * len(self.members)) // 3:
            return True  # Block accepted
        return False  # Block rejected

class ConsensusManager:
    def __init__(self, num_shards, validators):
        self.num_shards = num_shards
        self.validators = validators  # List of all validator IDs
        self.epoch = 0
        self.committees = self.assign_committees(self.epoch)

    def assign_committees(self, epoch):
        # Use epoch as seed for reproducibility
        rng = random.Random(epoch)
        shuffled = self.validators[:]
        rng.shuffle(shuffled)
        per_shard = len(shuffled) // self.num_shards
        return [Committee(shuffled[i*per_shard:(i+1)*per_shard]) for i in range(self.num_shards)]

    def rotate_committees(self):
        self.epoch += 1
        self.committees = self.assign_committees(self.epoch)

    def get_committee(self, shard_id):
        return self.committees[shard_id]
