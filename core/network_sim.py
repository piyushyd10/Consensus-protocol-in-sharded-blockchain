import threading
import queue
import time
import random

class NetworkNode:
    def __init__(self, node_id, network):
        self.node_id = node_id
        self.network = network
        self.inbox = queue.Queue()
        self.running = True
        self.thread = threading.Thread(target=self.run)
        self.thread.start()

    def send(self, target_id, message):
        self.network.send(self.node_id, target_id, message)

    def receive(self):
        try:
            return self.inbox.get(timeout=1)
        except queue.Empty:
            return None

    def run(self):
        while self.running:
            msg = self.receive()
            if msg:
                print(f"Node {self.node_id} received: {msg}")
            time.sleep(0.1)

    def stop(self):
        self.running = False
        self.thread.join()

class NetworkSimulator:
    def __init__(self, node_ids, latency=0.1, drop_rate=0.0):
        self.nodes = {nid: NetworkNode(nid, self) for nid in node_ids}
        self.latency = latency
        self.drop_rate = drop_rate

    def send(self, from_id, to_id, message):
        if random.random() < self.drop_rate:
            print(f"Message from {from_id} to {to_id} DROPPED")
            return
        def deliver():
            time.sleep(self.latency)
            self.nodes[to_id].inbox.put((from_id, message))
        threading.Thread(target=deliver).start()

    def broadcast(self, from_id, message):
        for nid in self.nodes:
            if nid != from_id:
                self.send(from_id, nid, message)

    def stop_all(self):
        for node in self.nodes.values():
            node.stop()

if __name__ == "__main__":
    node_ids = ["A", "B", "C", "D"]
    net = NetworkSimulator(node_ids, latency=0.2, drop_rate=0.1)
    net.nodes["A"].send("B", "Hello from A!")
    net.nodes["B"].broadcast("Broadcast from B!")
    time.sleep(2)
    net.stop_all()
