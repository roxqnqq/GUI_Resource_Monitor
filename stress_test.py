"""Test database performance with a large data set."""

from datetime import datetime
from time import perf_counter

from database import Database
from data_collector import Resources

db = Database("test_resources.db")
resources = Resources()

data = resources.collect_data()

data["speeds"] = {
    "read": 0,
    "write": 0,
    "download": 0,
    "upload": 0
}

start = perf_counter()

for i in range(100000):
    data["timestamp"] = datetime.now()
    db.save_data(data)

db.connection.commit()

end = perf_counter()

print(f"Insertion time: {end - start:.4f} seconds")

start = perf_counter()

history = db.get_history(100)

end = perf_counter()

print(f"Retrieval time: {end - start:.6f} seconds")
print(f"Retrieved records: {len(history)}")

db.close()
