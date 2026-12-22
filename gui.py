"""Create the application interface."""

import tkinter as tk

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from data_collector import Resources
from database import Database
from history_gui import HistoryGUI

BACKGROUND = "#E8D8DF"
SECTION_COLOR = "#FFF8FA"
TEXT_COLOR = "#59434D"
ACCENT_COLOR = "#B87C91"
SECONDARY_COLOR = "#9582AE"


class GUI:
    """Display system resource data."""

    def __init__(self, root):
        """Set up the main window using the given root."""
        self.root = root
        self.resources = Resources()
        self.database = Database()

        self.root.title("Resource Monitor")
        self.root.geometry("1000x700")
        self.root.configure(bg=BACKGROUND)

        self.create_title()
        self.create_tabs()

        self.live_frame = tk.Frame(self.root, bg=BACKGROUND)
        self.history_frame = tk.Frame(self.root, bg=BACKGROUND)

        self.create_dashboard()
        self.create_statistics()
        self.create_graphs()

        self.history_gui = HistoryGUI(self.history_frame, self.database)

        self.show_live()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.after(1000, self.update_data)

    def create_title(self):
        """Create the application title."""
        title = tk.Label(
            self.root,
            text="Resource Monitor",
            font=("Segoe UI", 24, "bold"),
            bg=BACKGROUND,
            fg=TEXT_COLOR
        )

        title.pack(pady=10)

    def create_dashboard(self):
        """Create the four resource sections."""
        dashboard = tk.Frame(self.live_frame, bg=BACKGROUND)
        dashboard.pack(fill="both", expand=True, padx=20, pady=5)

        dashboard.columnconfigure(0, weight=1, uniform="column")
        dashboard.columnconfigure(1, weight=1, uniform="column")
        dashboard.rowconfigure(0, weight=1, uniform="row")
        dashboard.rowconfigure(1, weight=1, uniform="row")

        self.cpu_frame = self.create_section(dashboard, "CPU", 0, 0)
        self.memory_frame = self.create_section(dashboard, "Memory", 0, 1)
        self.disk_frame = self.create_section(dashboard, "Disk", 1, 0)
        self.network_frame = self.create_section(dashboard, "Network", 1, 1)

    def create_section(self, parent, name, row, column):
        """Create and return a section in the given parent.

        Name is the section title. Row and column set its position.
        """
        frame = tk.Frame(parent, bg=SECTION_COLOR)
        frame.grid(row=row, column=column, padx=10, pady=5, sticky="nsew")

        label = tk.Label(
            frame,
            text=name,
            font=("Segoe UI", 16, "bold"),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR
        )

        label.pack(pady=5)

        return frame

    def create_statistics(self):
        """Create labels for resource statistics."""
        self.cpu_percent = tk.Label(
            self.cpu_frame,
            text="--%",
            font=("Segoe UI", 24, "bold"),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR
        )
        self.cpu_percent.pack()

        self.cpu_stats = tk.Label(
            self.cpu_frame,
            text="",
            font=("Segoe UI", 10),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR,
            justify="left"
        )
        self.cpu_stats.pack(pady=5)

        self.memory_percent = tk.Label(
            self.memory_frame,
            text="--%",
            font=("Segoe UI", 24, "bold"),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR
        )
        self.memory_percent.pack()

        self.memory_stats = tk.Label(
            self.memory_frame,
            text="",
            font=("Segoe UI", 10),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR,
            justify="left"
        )
        self.memory_stats.pack(pady=5)

        self.disk_percent = tk.Label(
            self.disk_frame,
            text="--%",
            font=("Segoe UI", 24, "bold"),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR
        )
        self.disk_percent.pack()

        self.disk_stats = tk.Label(
            self.disk_frame,
            text="",
            font=("Segoe UI", 10),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR,
            justify="left"
        )
        self.disk_stats.pack(pady=5)

        self.network_speed = tk.Label(
            self.network_frame,
            text="-- Mbps",
            font=("Segoe UI", 24, "bold"),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR
        )
        self.network_speed.pack()

        self.network_stats = tk.Label(
            self.network_frame,
            text="",
            font=("Segoe UI", 10),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR,
            justify="left"
        )
        self.network_stats.pack(pady=5)

    def create_graph(self, parent, ylabel):
        """Create and return a graph in the given parent."""
        figure = Figure(figsize=(4, 2), dpi=100, facecolor=SECTION_COLOR)

        axes = figure.add_subplot(111)
        axes.set_facecolor("#F8EFF2")
        axes.set_ylabel(ylabel, color=TEXT_COLOR)
        axes.set_xlabel("Time (s)", color=TEXT_COLOR)
        axes.tick_params(colors=TEXT_COLOR, labelsize=8)
        axes.grid(alpha=0.2)
        for spine in axes.spines.values():
            spine.set_color("#D8C4CE")

        figure.subplots_adjust(left=0.15, right=0.95, bottom=0.32, top=0.95)

        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)

        return axes, canvas

    def create_graphs(self):
        """Create the resource usage graphs."""
        self.cpu_axes, self.cpu_canvas = self.create_graph(
            self.cpu_frame, "Usage (%)"
        )

        self.cpu_axes.set_ylim(0, 100)
        self.cpu_axes.set_xlim(-60, 0)

        self.cpu_line, = self.cpu_axes.plot(
            [], [],
            color=ACCENT_COLOR,
            linewidth=2
        )

        self.cpu_canvas.draw()

        self.memory_axes, self.memory_canvas = self.create_graph(
            self.memory_frame, "Usage (%)"
        )

        self.memory_axes.set_ylim(0, 100)
        self.memory_axes.set_xlim(-60, 0)

        self.memory_line, = self.memory_axes.plot(
            [], [],
            color=ACCENT_COLOR,
            linewidth=2
        )

        self.memory_canvas.draw()

        self.disk_axes, self.disk_canvas = self.create_graph(
            self.disk_frame, "MB/s"
        )

        self.disk_axes.set_xlim(-60, 0)
        self.disk_axes.set_ylim(0, 1)

        self.read_line, = self.disk_axes.plot(
            [], [],
            color=ACCENT_COLOR,
            linewidth=2,
            label="Read"
        )

        self.write_line, = self.disk_axes.plot(
            [], [],
            color=SECONDARY_COLOR,
            linewidth=2,
            label="Write"
        )

        self.disk_axes.legend(loc="upper left", fontsize=8)
        self.disk_canvas.draw()

        self.network_axes, self.network_canvas = self.create_graph(
            self.network_frame, "Mbps"
        )

        self.network_axes.set_xlim(-60, 0)
        self.network_axes.set_ylim(0, 1)

        self.download_line, = self.network_axes.plot(
            [], [],
            color=ACCENT_COLOR,
            linewidth=2,
            label="Download"
        )

        self.upload_line, = self.network_axes.plot(
            [], [],
            color=SECONDARY_COLOR,
            linewidth=2,
            label="Upload"
        )

        self.network_axes.legend(loc="upper left", fontsize=8)
        self.network_canvas.draw()

    def update_graphs(self):
        """Update graphs using the stored resource history."""
        history = self.resources.history
        latest_time = history[-1]["timestamp"]

        times = []
        cpu_values = []
        memory_values = []
        read_values = []
        write_values = []
        download_values = []
        upload_values = []

        for data in history:
            elapsed = data["timestamp"] - latest_time
            elapsed = elapsed.total_seconds()

            times.append(elapsed)
            cpu_values.append(data["cpu"]["percent"])
            memory_values.append(data["memory"]["percent"])

            speeds = data["speeds"]

            read_values.append(speeds["read"] / (1000 ** 2))
            write_values.append(speeds["write"] / (1000 ** 2))

            download_values.append(speeds["download"] * 8 / (1000 ** 2))

            upload_values.append(speeds["upload"] * 8 / (1000 ** 2))

        self.cpu_line.set_data(times, cpu_values)
        self.memory_line.set_data(times, memory_values)

        self.read_line.set_data(times, read_values)
        self.write_line.set_data(times, write_values)

        self.download_line.set_data(times, download_values)
        self.upload_line.set_data(times, upload_values)

        disk_max = max(read_values + write_values)
        network_max = max(download_values + upload_values)

        self.disk_axes.set_ylim(0, max(1, disk_max * 1.2))
        self.network_axes.set_ylim(0, max(1, network_max * 1.2))

        self.cpu_canvas.draw_idle()
        self.memory_canvas.draw_idle()
        self.disk_canvas.draw_idle()
        self.network_canvas.draw_idle()

    def calculate_speeds(self):
        """Return disk and network transfer speeds in bytes/s."""
        speeds = {
            "read": 0,
            "write": 0,
            "download": 0,
            "upload": 0
        }

        history = self.resources.history

        if len(history) < 2:
            return speeds

        current = history[-1]
        previous = history[-2]

        elapsed = current["timestamp"] - previous["timestamp"]
        elapsed = elapsed.total_seconds()

        if elapsed <= 0:
            return speeds

        current_disk = current["disk"]
        previous_disk = previous["disk"]
        current_net = current["network"]
        previous_net = previous["network"]

        read = current_disk["read_bytes"] - previous_disk["read_bytes"]
        write = current_disk["write_bytes"] - previous_disk["write_bytes"]
        download = current_net["received"] - previous_net["received"]
        upload = current_net["sent"] - previous_net["sent"]

        speeds["read"] = read / elapsed
        speeds["write"] = write / elapsed
        speeds["download"] = download / elapsed
        speeds["upload"] = upload / elapsed

        return speeds

    def update_data(self):
        """Collect and display the latest resource data."""
        data = self.resources.collect_data()

        cpu = data["cpu"]
        memory = data["memory"]
        disk = data["disk"]
        speeds = self.calculate_speeds()
        data["speeds"] = speeds
        self.database.save_data(data)

        self.cpu_percent.config(text=f"{cpu['percent']}%")

        self.cpu_stats.config(
            text=(
                f"Physical cores: {cpu['physical_cores']}\n"
                f"Logical cores: {cpu['logical_cores']}\n"
                f"Frequency: {cpu['frequency']} MHz"
            )
        )

        total = memory["total"] / (1024 ** 3)
        used = memory["used"] / (1024 ** 3)
        available = memory["available"] / (1024 ** 3)

        self.memory_percent.config(text=f"{memory['percent']}%")

        self.memory_stats.config(
            text=(
                f"Total: {total:.2f} GB\n"
                f"Used: {used:.2f} GB\n"
                f"Available: {available:.2f} GB"
            )
        )

        disk_total = disk["total"] / (1024 ** 3)
        disk_used = disk["used"] / (1024 ** 3)
        disk_free = disk["free"] / (1024 ** 3)

        read = speeds["read"] / (1000 ** 2)
        write = speeds["write"] / (1000 ** 2)

        self.disk_percent.config(text=f"{disk['percent']}%")

        self.disk_stats.config(
            text=(
                f"Total: {disk_total:.2f} GB\n"
                f"Used: {disk_used:.2f} | Free: {disk_free:.2f} GB\n"
                f"Read: {read:.2f} | Write: {write:.2f} MB/s"
            )
        )

        download = speeds["download"] * 8 / (1000 ** 2)
        upload = speeds["upload"] * 8 / (1000 ** 2)

        self.network_speed.config(text=f"{download:.2f} Mbps")

        self.network_stats.config(
            text=(
                f"Download: {download:.2f} Mbps\n"
                f"Upload: {upload:.2f} Mbps"
            )
        )

        self.update_graphs()
        self.root.after(1000, self.update_data)

    def create_tabs(self):
        """Create the application navigation tabs."""
        tabs = tk.Frame(self.root, bg=BACKGROUND)
        tabs.pack(fill="x", padx=30, pady=5)

        self.live_button = tk.Button(
            tabs,
            text="Live Monitor",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.show_live
        )
        self.live_button.pack(side="left", fill="x", expand=True)

        self.history_button = tk.Button(
            tabs,
            text="Resource History",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.show_history
        )
        self.history_button.pack(side="left", fill="x", expand=True)

    def show_live(self):
        """Display the live monitoring page."""
        self.history_frame.pack_forget()
        self.live_frame.pack(fill="both", expand=True)

        self.live_button.config(bg=ACCENT_COLOR, fg="white")
        self.history_button.config(bg=SECTION_COLOR, fg=TEXT_COLOR)

    def show_history(self):
        """Display the historical resource page."""
        self.live_frame.pack_forget()
        self.history_frame.pack(fill="both", expand=True)

        self.live_button.config(bg=SECTION_COLOR, fg=TEXT_COLOR)
        self.history_button.config(bg=ACCENT_COLOR, fg="white")

    def on_close(self):
        """Close the database and application window."""
        self.database.close()
        self.root.destroy()
