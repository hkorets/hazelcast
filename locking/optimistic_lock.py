"""
Завдання 2.4 — Інкремент з ОПТИМІСТИЧНИМ блокуванням
Запуск одночасно в 3 терміналах:
  python optimistic_lock.py 1
  python optimistic_lock.py 2
  python optimistic_lock.py 3
"""
import hazelcast
import time
import sys

client_id = sys.argv[1] if len(sys.argv) > 1 else "1"

client = hazelcast.HazelcastClient(
    cluster_name="dev",
    cluster_members=["localhost:5701", "localhost:5702", "localhost:5703"],
)

dist_map = client.get_map("lock-map-optimistic").blocking()
dist_map.put_if_absent("key", 0)

print(f"[Client {client_id}] Стартуємо інкремент з оптимістичним блокуванням...")
start = time.time()

retries_total = 0
for k in range(10_000):
    while True:
        old_value = dist_map.get("key")
        new_value = old_value + 1
        # CAS — оновлення спрацьовує тільки якщо значення не змінилось
        if dist_map.replace_if_same("key", old_value, new_value):
            break
        retries_total += 1   # конфлікт — повторюємо

elapsed = time.time() - start
final = dist_map.get("key")

print(f"[Client {client_id}] Готово!")
print(f"  Час:              {elapsed:.2f}s")
print(f"  Повторні спроби:  {retries_total} (CAS конфліктів)")
print(f"  Поточне значення: {final}")
print(f"  ✅ Результат має бути 30000 після всіх 3 клієнтів")

client.shutdown()
