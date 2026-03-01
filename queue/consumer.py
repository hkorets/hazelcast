
import hazelcast
import sys

consumer_id = sys.argv[1] if len(sys.argv) > 1 else "1"

client = hazelcast.HazelcastClient(
    cluster_name="dev",
    cluster_members=["localhost:5701", "localhost:5702", "localhost:5703"],
)

queue = client.get_queue("bounded-queue").blocking()

print(f"[Consumer {consumer_id}] Чекаємо на елементи з черги...")

count = 0
while True:
    item = queue.take()
    count += 1
    print(f"[Consumer {consumer_id}] ← received({item}), всього отримано: {count}")
