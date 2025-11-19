import random
from collections import defaultdict

class Committee:
    def __init__(self, members, credit_scores=None, w1=0.02, w2=0.5, beta=0.5, blacklist=None, credit_threshold=-0.5):
        self.credit_scores = credit_scores if credit_scores else {m: 0.5 for m in members}
        self.w1 = w1
        self.w2 = w2
        self.beta = beta
        self.credit_threshold = credit_threshold
        self.blacklist = set() if blacklist is None else blacklist
        # Exclude blacklisted/low-credit nodes from committee
        self.members = [m for m in members if self.credit_scores.get(m, 0.5) > self.credit_threshold and m not in self.blacklist]
    def remove_low_credit_nodes(self):
        for m in list(self.members):
            if self.credit_scores.get(m, 0.5) <= self.credit_threshold:
                self.blacklist.add(m)
                self.members.remove(m)

    def update_credit(self, member, behavior, num_attacks=1):
        """
        behavior ∈ {"honest", "attacked", "malicious"}
        """
        R_old = self.credit_scores.get(member, 0)

        if behavior == "honest":
            R_new = min((1 + self.w1) * R_old, 1)

        elif behavior == "attacked":
            R_new = (self.w2 ** num_attacks) * R_old

        elif behavior == "malicious":
            R_new = 0
            self.blacklist.add(member)
        else:
            return

        self.credit_scores[member] = R_new

        # Remove permanently if malicious
        if R_new == 0:
            self.members = [m for m in self.members if m != member]

    def select_leader(self):
        # Only nodes with credit ≥ β can lead
        eligible = {m: R for m, R in self.credit_scores.items() if R >= self.beta}
        if not eligible:
            return None
        return max(eligible, key=lambda m: eligible[m])

    def propose_block(self, block):
        # Remove nodes with credit below threshold before consensus
        self.remove_low_credit_nodes()
        leader = self.select_leader()
        if not leader:
            return False  # no eligible leader

        # Simulated voting logic
        votes_true = 0
        for member in self.members:
            if member in self.blacklist:
                continue

            # simple placeholder: first 2/3 honest, rest faulty
            idx = self.members.index(member)
            if idx < (2 * len(self.members)) // 3:
                votes_true += 1
                self.update_credit(member, "honest")
            else:
                self.update_credit(member, "attacked", num_attacks=1)

        if votes_true >= (2 * len(self.members)) // 3:
            # leader successful → reward
            self.update_credit(leader, "honest")
            return True
        else:
            # leader failed → penalize
            self.update_credit(leader, "attacked", num_attacks=1)
            return False


class ConsensusManager:
    def __init__(self, num_shards, validators, credit_threshold=-0.5):
        self.num_shards = num_shards
        self.validators = validators  # List of all validator IDs
        self.epoch = 0
        self.credit_scores = defaultdict(lambda: 0.5)  # Node credit scores
        self.blacklist = set()
        self.credit_threshold = credit_threshold
        self.committees = self.assign_committees(self.epoch)

    def assign_committees(self, epoch):
        # Use jump consistent hash for node allocation
        from core.jump_hash import jump_consistent_hash, node_id_to_int
        shard_members = [[] for _ in range(self.num_shards)]
        for node_id in self.validators:
            if node_id in self.blacklist or self.credit_scores.get(node_id, 0.5) <= self.credit_threshold:
                self.blacklist.add(node_id)
                continue
            key = node_id_to_int(node_id)
            shard = jump_consistent_hash(key + epoch, self.num_shards)  # Add epoch for rotation
            shard_members[shard].append(node_id)
        # Pass global credit scores and blacklist to committees
        return [Committee(members, credit_scores=self.credit_scores, blacklist=self.blacklist, credit_threshold=self.credit_threshold) for members in shard_members]

    def rotate_committees(self):
        self.epoch += 1
        self.committees = self.assign_committees(self.epoch)

    def get_committee(self, shard_id):
        return self.committees[shard_id]
