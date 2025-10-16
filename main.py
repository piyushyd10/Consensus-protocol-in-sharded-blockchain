from core.sharding import BeaconChain
from core.transaction import Transaction

DEMO_KEY = b'secret-demo-key'

def main():
	beacon = BeaconChain(num_shards=2)
	
	tx1 = Transaction(sender='UserA', recipient='UserB', amount=10)
	tx1.sign(DEMO_KEY)
	tx2 = Transaction(sender='UserC', recipient='UserD', amount=20)
	tx2.sign(DEMO_KEY)
	beacon.add_shard_block(0, [tx1])
	beacon.add_shard_block(1, [tx2])
	checkpoint = Transaction(sender='Beacon', recipient=None, amount=None)
	checkpoint.sign(DEMO_KEY)
	beacon.add_block([checkpoint])
	
	print('--- Beacon Chain ---')
	
	for b in beacon.chain:
		print(vars(b))
		
	for i, shard in enumerate(beacon.shards):
		print(f'--- Shard {i} Chain ---')
		for b in shard.chain:
			print(vars(b))

if __name__ == '__main__':
	main()
