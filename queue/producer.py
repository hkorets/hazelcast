"""
Завдання 2.5 — Продюсер черги (пише значення 1..100)
Запуск: python producer.py

Запускати після того як запущені consumer1.py і consumer2.py
Щоб побачити поведінку при заповненій черзі — запустіть без консьюмерів
"""
import hazelcast
import time

client = hazelcast.HazelcastClient(
    cluster_name="dev",
    cluster_members=["localhost:5701", "localhost:5702", "localhost:5703"],
)

queue = client.get_queue("bounded-queue").blocking()

print("Продюсер стартував. Пишемо 1..100 у чергу (max-size=10)...")
print("Якщо консьюмерів немає — продюсер заблокується після 10-го елемента\n")

for i in range(1, 101):
    print(f"[Producer] → put({i}), поточний розмір: {queue.size()}")
    queue.put(i)    # БЛОКУЄТЬСЯ якщо черга повна (max-size=10)
    time.sleep(0.1) # невелика затримка щоб красивіше бачити в консолі

print("\n[Producer] Всі 100 елементів відправлено!")
client.shutdown()
