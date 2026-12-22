# # """Test resource data storage and retrieval."""

# from database import Database
# from data_collector import Resources

# resources = Resources()
# db = Database()

# data = resources.collect_data()

# data["speeds"] = {
#     "read": 0,
#     "write": 0,
#     "download": 0,
#     "upload": 0
# }

# db.save_data(data)

# history = db.get_history(5)

# for row in history:
#     print(row)

# db.close()

"""Test historical data filtering."""

from datetime import datetime, timedelta

from database import Database

db = Database()

end = datetime.now()
start = end - timedelta(days=7)

history = db.get_history_by_interval(start, end)

print(f"Found records: {len(history)}")

for row in history[:5]:
    print(row)

db.close()
