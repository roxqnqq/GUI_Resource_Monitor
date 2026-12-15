
"""Collect and store system resource usage metrics."""

from datetime import datetime
from collections import deque
import psutil


class Resources:
    """Collect and store resource data."""

    def __init__(self):
        """Initialize resource history and CPU monitoring."""
        self.history = deque(maxlen=60)
        psutil.cpu_percent(interval=None)

    def cpu_data(self):
        """Return CPU usage, core counts and frequency in MHz."""
        data = {}
        data["percent"] = psutil.cpu_percent(interval=None)
        data["physical_cores"] = psutil.cpu_count(logical=False)
        data["logical_cores"] = psutil.cpu_count(logical=True)

        frequency = psutil.cpu_freq()
        if frequency is not None:
            data["frequency"] = frequency.current
        else:
            data["frequency"] = None

        return data

    def memory_data(self):
        """Return RAM sizes in bytes and usage as a percentage."""
        memory = psutil.virtual_memory()
        data = {}
        data["total"] = memory.total
        data["used"] = memory.used
        data["available"] = memory.available
        data["percent"] = memory.percent
        return data

    def collect_data(self):
        """Save and return resource data with the current time."""
        data = {}
        data["cpu"] = self.cpu_data()
        data["memory"] = self.memory_data()
        data["disk"] = self.disk_data()
        data["network"] = self.network_data()
        data["timestamp"] = datetime.now()

        self.history.append(data)
        return data

    def disk_data(self):
        """Return disk space and read and write data in bytes."""
        disk = psutil.disk_usage("C:\\")
        io = psutil.disk_io_counters()

        data = {}
        data["total"] = disk.total
        data["used"] = disk.used
        data["free"] = disk.free
        data["percent"] = disk.percent
        data["read_bytes"] = io.read_bytes
        data["write_bytes"] = io.write_bytes

        return data
    
    def network_data(self):
        """Return the number of bytes sent and received."""
        network = psutil.net_io_counters()

        data = {}
        data["sent"] = network.bytes_sent
        data["received"] = network.bytes_recv

        return data