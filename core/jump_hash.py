import struct

def jump_consistent_hash(key, num_buckets):
    """
    Jump Consistent Hash as described by John Lamping and Eric Veach (2014).
    Args:
        key (int): The key to hash (should be a 64-bit integer).
        num_buckets (int): Number of buckets (shards).
    Returns:
        int: The bucket (shard) index for the key.
    """
    b = -1
    j = 0
    while j < num_buckets:
        b = j
        key = (key * 2862933555777941757 + 1) & 0xFFFFFFFFFFFFFFFF
        j = int((b + 1) * ((1 << 31) / ((key >> 33) + 1)))
    return b

def node_id_to_int(node_id):
    """Convert a node_id string to a 64-bit integer hash."""
    return struct.unpack('>Q', struct.pack('>d', float(abs(hash(node_id)) % 1e10)))[0]

# Example usage:
if __name__ == "__main__":
    num_shards = 4
    node_ids = ["V1", "V2", "V3", "V4", "V5", "V6"]
    for node_id in node_ids:
        key = node_id_to_int(node_id)
        shard = jump_consistent_hash(key, num_shards)
        print(f"Node {node_id} allocated to shard {shard}")
