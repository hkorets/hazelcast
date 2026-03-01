
import hazelcast
import time
import sys

client_id = sys.argv[1] if len(sys.argv) > 1 else "1"

client = hazelcast.HazelcastClient(
    cluster_name="dev",
    cluster_members=["localhost:5701", "localhost:5702", "localhost:5703"],
)

dist_map = client.get_map("lock-map-no-lock").blocking()
dist_map.put_if_absent("key", 0)

print(f"[Client {client_id}] Стартуємо інкремент без блокування...")
start = time.time()

for k in range(10_000):
    value = dist_map.get("key")
    value += 1
    dist_map.put("key", value)

elapsed = time.time() - start
final = dist_map.get("key")

print(f"[Client {client_id}] Готово!")
print(f"  Час:              {elapsed:.2f}s")
print(f"  Поточне значення: {final}")
print(f"  Очікується:       30000 (після всіх 3 клієнтів)")
print(f"  ⚠️  Race condition — фінальне значення буде < 30000")

client.shutdown()
