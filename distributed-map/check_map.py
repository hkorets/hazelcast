
import hazelcast


client = hazelcast.HazelcastClient(
    cluster_name="dev",
    cluster_members=["localhost:5701"],
)

dist_map = client.get_map("test-map").blocking()
size = dist_map.size()

print(f"Поточний розмір мапи: {size} / 1001")
if size == 1001:
    print("✅ Дані збережені повністю")
else:
    print(f"❌ Втрата даних: {1001 - size} записів втрачено ({(1001 - size) / 1001 * 100:.1f}%)")

client.shutdown()
