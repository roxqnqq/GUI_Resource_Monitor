
"""Store and retrieve historical resource data."""

import sqlite3


class Database:
    """Manage the resource history database."""

    def __init__(self, path="resources.db"):
        """Open a connection to the local database."""
        self.connection = sqlite3.connect(path)
        self.pending_records = 0
        self.create_table()

    def create_table(self):
        """Create the resource history table if it does not exist."""
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS resource_history (
                id INTEGER PRIMARY KEY,
                timestamp TEXT NOT NULL,
                cpu_percent REAL,
                cpu_frequency REAL,
                memory_percent REAL,
                memory_used INTEGER,
                memory_available INTEGER,
                disk_percent REAL,
                disk_used INTEGER,
                disk_free INTEGER,
                disk_read REAL,
                disk_write REAL,
                network_download REAL,
                network_upload REAL
            )
        """)

        self.connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp
            ON resource_history(timestamp)
        """)

        self.connection.commit()

    def save_data(self, data):
        """Save a resource measurement to the database."""
        cpu = data["cpu"]
        memory = data["memory"]
        disk = data["disk"]
        speeds = data["speeds"]

        self.connection.execute("""
            INSERT INTO resource_history (
                timestamp,
                cpu_percent,
                cpu_frequency,
                memory_percent,
                memory_used,
                memory_available,
                disk_percent,
                disk_used,
                disk_free,
                disk_read,
                disk_write,
                network_download,
                network_upload
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["timestamp"].isoformat(),
            cpu["percent"],
            cpu["frequency"],
            memory["percent"],
            memory["used"],
            memory["available"],
            disk["percent"],
            disk["used"],
            disk["free"],
            speeds["read"],
            speeds["write"],
            speeds["download"],
            speeds["upload"]
        ))

        self.pending_records += 1

        if self.pending_records >= 10:
            self.connection.commit()
            self.pending_records = 0

    def get_history(self, limit=100):
        """Return the most recent resource measurements."""
        cursor = self.connection.execute("""
            SELECT *
            FROM resource_history
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))

        return cursor.fetchall()

    def get_history_by_interval(self, start, end):
        """Return resource measurements within a time interval."""
        cursor = self.connection.execute("""
            SELECT *
            FROM resource_history
            WHERE timestamp BETWEEN ? AND ?
            ORDER BY timestamp ASC
        """, (start.isoformat(), end.isoformat()))

        return cursor.fetchall()

    def close(self):
        """Save pending records and close the database connection."""
        self.connection.commit()
        self.connection.close()
