"""
Завдання 2.3 — Записати 1000 значень у Distributed Map
Запуск: python fill_map.py
"""
import hazelcast

client = hazelcast.HazelcastClient(
    cluster_name="dev",
    cluster_members=["localhost:5701", "localhost:5702", "localhost:5703"],
)

dist_map = client.get_map("test-map").blocking()

print("Записуємо 1000 значень...")
for i in range(1001):
    dist_map.put(str(i), f"value_{i}")

print(f"Розмір мапи: {dist_map.size()}")
print("Відкрийте Management Center: http://localhost:8080")
print("Maps → test-map → щоб побачити розподіл ключів по нодах")

client.shutdown()
