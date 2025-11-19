from core.sharding import BeaconChain
from core.consensus import ConsensusManager
from core.transaction import Transaction
from core.state import AccountState
from core.validation import validate_transaction
from core.ed25519_demo import generate_keypair
from core.network_sim import NetworkSimulator

def main():
	num_shards = 2
	# Example validator IDs
	validators = ['V1', 'V2', 'V3', 'V4', 'V5', 'V6']
	consensus_mgr = ConsensusManager(num_shards, validators)
	beacon = BeaconChain(num_shards=num_shards, consensus_mgr=consensus_mgr)
	state = AccountState()
	# Networking simulation: each validator is a node
	network = NetworkSimulator(validators, latency=0.2, drop_rate=0.1)
	# Initialize accounts
	state.set_account('UserA', balance=100, nonce=0)
	state.set_account('UserB', balance=50, nonce=0)
	state.set_account('UserC', balance=100, nonce=0)
	state.set_account('UserD', balance=50, nonce=0)

	# Generate keypairs for UserA and UserC
	sk_a, pk_a = generate_keypair()
	sk_c, pk_c = generate_keypair()

	# Create and sign transactions with correct nonces and public keys
	tx1 = Transaction(sender='UserA', recipient='UserB', amount=10, public_key=pk_a, nonce=state.get_nonce('UserA'))
	tx1.sign(sk_a)
	tx2 = Transaction(sender='UserC', recipient='UserD', amount=20, public_key=pk_c, nonce=state.get_nonce('UserC'))
	tx2.sign(sk_c)

	# Cross-shard transaction: UserA sends to UserD in another shard
	cross_tx = Transaction(sender='UserA', recipient='UserD', amount=5, public_key=pk_a, nonce=state.get_nonce('UserA'), cross_shard=True)
	cross_tx.sign(sk_a)


	# Validate transactions before adding to blocks
	for tx in [tx1, tx2, cross_tx]:
		ok, err = validate_transaction(tx, state)
		if not ok:
			print(f"Transaction invalid: {err}")

	# Add blocks, then apply transactions to state only if block addition succeeds
	cross_shard_atomic = False
	try:
		epoch = consensus_mgr.epoch
		print(f"\n--- Committees Before Shard 0 Block ---")
		for i, committee in enumerate(consensus_mgr.committees):
			print(f'Shard {i} committee: {committee.members}')
		print("Credit Scores BEFORE Shard 0 Block:")
		for v, score in consensus_mgr.credit_scores.items():
			print(f"{v}: {score:.2f}")
		print(f"Blacklist BEFORE: {sorted(list(consensus_mgr.blacklist))}")
		beacon.add_shard_block(0, [tx1, cross_tx], state, epoch)
		state.apply_tx(tx1)
		block0 = beacon.shards[0].chain[-1]
		network.broadcast('V1', f"Shard 0 new block: {block0.hash}")
		print("\nCredit Scores AFTER Shard 0 Block:")
		for v, score in consensus_mgr.credit_scores.items():
			print(f"{v}: {score:.2f}")
		print(f"Blacklist AFTER: {sorted(list(consensus_mgr.blacklist))}")
		for i, committee in enumerate(consensus_mgr.committees):
			print(f'Shard {i} committee: {committee.members}')
		# For cross-shard, create a receipt in recipient shard
		if cross_tx.cross_shard:
			receipt_id = f"{cross_tx.sender}-{cross_tx.nonce}"
			recipient_nonce = state.get_nonce(cross_tx.recipient)
			receipt_tx = Transaction(sender=cross_tx.sender, recipient=cross_tx.recipient, amount=cross_tx.amount, public_key=cross_tx.public_key, nonce=recipient_nonce, cross_shard=True, receipt_id=receipt_id)
			receipt_tx.sign(sk_a)
			print("Credit Scores BEFORE Shard 1 Receipt Block:")
			for v, score in consensus_mgr.credit_scores.items():
				print(f"{v}: {score:.2f}")
			print(f"Blacklist BEFORE: {sorted(list(consensus_mgr.blacklist))}")
			try:
				beacon.add_shard_block(1, [receipt_tx], state, epoch)
				block1 = beacon.shards[1].chain[-1]
				network.broadcast('V2', f"Shard 1 new block: {block1.hash}")
				print("\nCredit Scores AFTER Shard 1 Receipt Block:")
				for v, score in consensus_mgr.credit_scores.items():
					print(f"{v}: {score:.2f}")
				print(f"Blacklist AFTER: {sorted(list(consensus_mgr.blacklist))}")
				for i, committee in enumerate(consensus_mgr.committees):
					print(f'Shard {i} committee: {committee.members}')
				source_included = any(t.receipt_id == None and t.sender == cross_tx.sender and t.nonce == cross_tx.nonce for t in beacon.shards[0].chain[-1].transactions)
				receipt_included = any(t.receipt_id == receipt_id for t in beacon.shards[1].chain[-1].transactions)
				if source_included and receipt_included:
					state.apply_tx(receipt_tx)
					cross_shard_atomic = True
			except ValueError as e:
				print(f"Cross-shard receipt block error: {e}")
	except ValueError as e:
		print(f"Shard block error: {e}")
	try:
		epoch = consensus_mgr.epoch
		print("Credit Scores BEFORE Shard 1 Block:")
		for v, score in consensus_mgr.credit_scores.items():
			print(f"{v}: {score:.2f}")
		print(f"Blacklist BEFORE: {sorted(list(consensus_mgr.blacklist))}")
		beacon.add_shard_block(1, [tx2], state, epoch)
		state.apply_tx(tx2)
		block1 = beacon.shards[1].chain[-1]
		network.broadcast('V3', f"Shard 1 new block: {block1.hash}")
		print("\nCredit Scores AFTER Shard 1 Block:")
		for v, score in consensus_mgr.credit_scores.items():
			print(f"{v}: {score:.2f}")
		print(f"Blacklist AFTER: {sorted(list(consensus_mgr.blacklist))}")
		for i, committee in enumerate(consensus_mgr.committees):
			print(f'Shard {i} committee: {committee.members}')
	except ValueError as e:
		print(f"Shard 1 block error: {e}")

	# Beacon checkpoint: include latest shard heads
	shard_heads = {f"shard_{i}": beacon.shards[i].chain[-1].hash for i in range(len(beacon.shards))}
	checkpoint = Transaction(sender='Beacon', recipient=None, amount=None, public_key=pk_a)
	checkpoint.sign(sk_a)
	beacon.add_block([checkpoint], state, epoch)
	block_beacon = beacon.chain[-1]
	network.broadcast('V4', f"Beacon new block: {block_beacon.hash}")
	print('--- Beacon Checkpoint ---')
	print(shard_heads)

	# Print atomicity status for cross-shard transaction
	print(f'Cross-shard atomicity: {"SUCCESS" if cross_shard_atomic else "FAILED"}')

	# Finality: a block is finalized if its hash is included in a beacon checkpoint
	def is_finalized(shard_id, block_hash):
		for b in beacon.chain:
			for t in b.transactions:
				if t.sender == 'Beacon':
					heads = {f"shard_{i}": beacon.shards[i].chain[-1].hash for i in range(len(beacon.shards))}
					if heads.get(f"shard_{shard_id}") == block_hash:
						return True
		return False

	print('\n--- Finality Check ---')
	for i, shard in enumerate(beacon.shards):
		finalized = is_finalized(i, shard.chain[-1].hash)
		print(f'Shard {i} block {shard.chain[-1].index} finalized: {finalized}')

	# Beacon checkpoint: include latest shard heads
	shard_heads = {f"shard_{i}": beacon.shards[i].chain[-1].hash for i in range(len(beacon.shards))}
	checkpoint = Transaction(sender='Beacon', recipient=None, amount=None, public_key=pk_a)
	checkpoint.sign(sk_a)
	beacon.add_block([checkpoint], state, epoch)
	block_beacon = beacon.chain[-1]
	network.broadcast('V5', f"Beacon new block: {block_beacon.hash}")
	print('--- Beacon Checkpoint ---')
	print(shard_heads)

	print('--- Beacon Chain ---')
	for b in beacon.chain:
		print(vars(b))
	for i, shard in enumerate(beacon.shards):
		print(f'--- Shard {i} Chain ---')
		for b in shard.chain:
			print(vars(b))

	# Rotate committees and show new assignments for next epoch
	print('\n--- Committee Rotation Demo ---')
	print("Credit Scores BEFORE Committee Rotation:")
	for v, score in consensus_mgr.credit_scores.items():
		print(f"{v}: {score:.2f}")
	print(f"Blacklist BEFORE: {sorted(list(consensus_mgr.blacklist))}")
	consensus_mgr.rotate_committees()
	print(f"Blacklist AFTER Rotation: {sorted(list(consensus_mgr.blacklist))}")
	for i, committee in enumerate(consensus_mgr.committees):
		print(f'Epoch {consensus_mgr.epoch} - Shard {i} committee: {committee.members}')
	print("\nCredit Scores AFTER Committee Rotation:")
	for v, score in consensus_mgr.credit_scores.items():
		print(f"{v}: {score:.2f}")
	# Stop network simulation threads
	network.stop_all()

if __name__ == '__main__':
	main()
