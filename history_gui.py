"""Display historical resource usage."""

import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates

BACKGROUND = "#E8D8DF"
SECTION_COLOR = "#FFF8FA"
TEXT_COLOR = "#59434D"
ACCENT_COLOR = "#B87C91"
SECONDARY_COLOR = "#9582AE"

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


class HistoryGUI:
    """Display historical resource data."""

    def __init__(self, parent, database):
        """Initialize the history page."""
        self.database = database
        self.window = parent
        self.history = []

        self.selected_resource = "CPU"
        self.resource_buttons = {}
        self.drag_start = None

        self.create_filters()
        self.create_content()
        self.set_interval(30)

    def create_filters(self):
        """Create the time interval selection controls."""
        filters = tk.Frame(self.window, bg=SECTION_COLOR)
        filters.pack(fill="x", padx=30, pady=10)

        interval = tk.Frame(filters, bg=SECTION_COLOR)
        interval.pack(padx=10, pady=10)

        tk.Label(
            interval,
            text="From:",
            bg=SECTION_COLOR,
            fg=TEXT_COLOR,
            font=("Segoe UI", 11)
        ).pack(side="left", padx=5)

        self.start_entry = tk.Entry(
            interval,
            width=22,
            font=("Segoe UI", 11),
            fg=TEXT_COLOR
        )
        self.start_entry.pack(side="left", padx=5)

        tk.Label(
            interval,
            text="To:",
            bg=SECTION_COLOR,
            fg=TEXT_COLOR,
            font=("Segoe UI", 11)
        ).pack(side="left", padx=5)

        self.end_entry = tk.Entry(
            interval,
            width=22,
            font=("Segoe UI", 11),
            fg=TEXT_COLOR
        )
        self.end_entry.pack(side="left", padx=5)

        tk.Button(
            interval,
            text="Apply",
            bg=ACCENT_COLOR,
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.apply_filters
        ).pack(side="left", padx=10)

        self.create_quick_filters(filters)

    def create_quick_filters(self, parent):
        """Create shortcuts for common time intervals."""
        shortcuts = tk.Frame(parent, bg=SECTION_COLOR)
        shortcuts.pack(pady=(0, 10))

        options = [
            ("Last 5 min", 5),
            ("Last 30 min", 30),
            ("Last hour", 60),
            ("Today", None)
        ]

        for text, minutes in options:
            button = tk.Button(
                shortcuts,
                text=text,
                font=("Segoe UI", 10),
                bg=BACKGROUND,
                fg=TEXT_COLOR,
                relief="flat",
                cursor="hand2",
                command=lambda m=minutes: self.set_interval(m)
            )
            button.pack(side="left", padx=5)

    def set_interval(self, minutes):
        """Set the selected time interval."""
        end = datetime.now()

        if minutes is None:
            start = end.replace(
                hour=0, minute=0, second=0, microsecond=0
            )
        else:
            start = end - timedelta(minutes=minutes)

        self.start_entry.delete(0, tk.END)
        self.start_entry.insert(0, start.strftime(DATE_FORMAT))

        self.end_entry.delete(0, tk.END)
        self.end_entry.insert(0, end.strftime(DATE_FORMAT))

        self.apply_filters()

    def apply_filters(self):
        """Load resource data for the selected interval."""
        try:
            start = datetime.strptime(
                self.start_entry.get(), DATE_FORMAT
            )
            end = datetime.strptime(
                self.end_entry.get(), DATE_FORMAT
            )
        except ValueError:
            messagebox.showerror(
                "Invalid date",
                "Use the format YYYY-MM-DD HH:MM:SS.",
                parent=self.window
            )
            return

        if start > end:
            messagebox.showerror(
                "Invalid interval",
                "Start time must not be after end time.",
                parent=self.window
            )
            return

        end = end.replace(microsecond=999999)

        self.start_time = start
        self.end_time = end

        self.history = self.database.get_history_by_interval(start, end)

        self.update_graph()

    def create_content(self):
        """Create the resource sidebar and graph section."""
        content = tk.Frame(self.window, bg=BACKGROUND)
        content.pack(fill="both", expand=True, padx=30, pady=10)

        self.sidebar = tk.Frame(content, bg=BACKGROUND, width=200)
        self.sidebar.pack(side="left", fill="y", padx=(0, 15))
        self.sidebar.pack_propagate(False)

        self.graph_frame = tk.Frame(content, bg=SECTION_COLOR)
        self.graph_frame.pack(side="left", fill="both", expand=True)

        self.graph_title = tk.Label(
            self.graph_frame,
            text="CPU Usage",
            font=("Segoe UI", 18, "bold"),
            bg=SECTION_COLOR,
            fg=TEXT_COLOR
        )
        self.graph_title.pack(pady=10)

        self.create_statistics()
        self.create_navigation()
        self.create_graph()
        self.create_sidebar()

    def create_sidebar(self):
        """Create the resource selection buttons."""
        resources = ["CPU", "Memory", "Disk", "Network"]

        for resource in resources:
            button = tk.Button(
                self.sidebar,
                text=resource,
                font=("Segoe UI", 14, "bold"),
                bg=SECTION_COLOR,
                fg=TEXT_COLOR,
                relief="flat",
                cursor="hand2",
                anchor="w",
                padx=20,
                pady=20,
                command=lambda r=resource: self.select_resource(r)
            )

            button.pack(fill="x", pady=(0, 10))
            self.resource_buttons[resource] = button

        self.select_resource("CPU")

    def select_resource(self, resource):
        """Select a resource and update the sidebar."""
        self.selected_resource = resource

        for name, button in self.resource_buttons.items():
            if name == resource:
                button.config(bg=ACCENT_COLOR, fg="white")
            else:
                button.config(bg=SECTION_COLOR, fg=TEXT_COLOR)

        self.graph_title.config(text=f"{resource} Usage")
        self.update_graph()

    def create_graph(self):
        """Create the historical resource graph."""
        self.figure = Figure(
            figsize=(8, 4),
            dpi=100,
            facecolor=SECTION_COLOR
        )

        self.axes = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=self.graph_frame
        )

        self.canvas.get_tk_widget().pack(
            fill="both", expand=True, padx=15, pady=10
        )
        self.canvas.mpl_connect("button_press_event", self.start_drag)
        self.canvas.mpl_connect("motion_notify_event", self.drag_view)
        self.canvas.mpl_connect("button_release_event", self.stop_drag)

    def update_graph(self):
        """Display historical data for the selected resource."""
        self.drag_start = None
        self.axes.clear()

        self.axes.set_facecolor("#F8EFF2")
        self.axes.tick_params(colors=TEXT_COLOR, labelsize=9)
        self.axes.grid(alpha=0.2)

        for spine in self.axes.spines.values():
            spine.set_color("#D8C4CE")

        if not self.history:
            self.axes.text(
                0.5, 0.5,
                "No data available for this interval.",
                ha="center",
                va="center",
                color=TEXT_COLOR,
                transform=self.axes.transAxes
            )
            self.axes.set_xticks([])
            self.axes.set_yticks([])
            self.canvas.draw_idle()
            self.update_statistics([], "")
            return

        times = [
            datetime.fromisoformat(row[1])
            for row in self.history
        ]

        if self.selected_resource == "CPU":
            values = [row[2] for row in self.history]

            plot_times, plot_values = self.handle_gaps(times, values)
            self.axes.plot(
                    plot_times,
                    plot_values,
                    color=ACCENT_COLOR,
                    linewidth=0.8,
                    alpha=0.8
                    )
            self.axes.set_ylabel("Usage (%)")
            self.axes.set_ylim(0, 100)
            self.update_statistics(values, "%")

        elif self.selected_resource == "Memory":
            values = [row[4] for row in self.history]

            plot_times, plot_values = self.handle_gaps(times, values)

            self.axes.plot(
                plot_times,
                plot_values,
                color=ACCENT_COLOR,
                linewidth=0.8,
                alpha=0.8
            )

            self.axes.set_ylabel("Usage (%)")
            self.axes.set_ylim(0, 100)
            self.update_statistics(values, "%")

        elif self.selected_resource == "Disk":
            read = [row[10] / 10**6 for row in self.history]
            write = [row[11] / 10**6 for row in self.history]

            plot_times, plot_read = self.handle_gaps(times, read)
            _, plot_write = self.handle_gaps(times, write)

            self.axes.plot(
                plot_times, plot_read,
                color=ACCENT_COLOR, label="Read",
                linewidth=0.8, alpha=0.8
            )
            self.axes.plot(
                plot_times, plot_write,
                color=SECONDARY_COLOR, label="Write",
                linewidth=0.8, alpha=0.8
            )

            self.axes.set_ylabel("MB/s")
            self.axes.set_ylim(bottom=0)
            self.update_statistics(read, "MB/s", write)
            self.axes.legend()

        elif self.selected_resource == "Network":
            download = [row[12] * 8 / 10**6 for row in self.history]
            upload = [row[13] * 8 / 10**6 for row in self.history]

            plot_times, plot_download = self.handle_gaps(times, download)
            _, plot_upload = self.handle_gaps(times, upload)

            self.axes.plot(
                plot_times, plot_download,
                color=ACCENT_COLOR, label="Download",
                linewidth=0.8, alpha=0.8
            )
            self.axes.plot(
                plot_times, plot_upload,
                color=SECONDARY_COLOR, label="Upload",
                linewidth=0.8, alpha=0.8
            )

            self.axes.set_ylabel("Mbps")
            self.axes.set_ylim(bottom=0)
            self.update_statistics(download, "Mbps", upload)
            self.axes.legend()

        self.axes.set_xlim(self.start_time, self.end_time)

        locator = mdates.AutoDateLocator()
        formatter = mdates.ConciseDateFormatter(locator)

        self.axes.xaxis.set_major_locator(locator)
        self.axes.xaxis.set_major_formatter(formatter)

        self.axes.set_xlabel("Time", color=TEXT_COLOR)
        self.axes.yaxis.label.set_color(TEXT_COLOR)

        self.figure.tight_layout()
        self.canvas.draw_idle()

    def create_statistics(self):
        """Create the historical statistics section."""
        self.stats_frame = tk.Frame(
            self.graph_frame,
            bg=SECTION_COLOR
        )
        self.stats_frame.pack(
            side="bottom", fill="x", padx=15, pady=(0, 15)
        )

        self.stats_labels = {}

        statistics = ["Minimum", "Maximum", "Average", "Samples"]

        for name in statistics:
            card = tk.Frame(self.stats_frame, bg="#F8EFF2")
            card.pack(side="left", fill="both", expand=True, padx=5)

            tk.Label(
                card,
                text=name,
                font=("Segoe UI", 11),
                bg="#F8EFF2",
                fg=TEXT_COLOR
            ).pack(pady=(8, 2))

            value = tk.Label(
                card,
                text="--",
                font=("Segoe UI", 14, "bold"),
                bg="#F8EFF2",
                fg=TEXT_COLOR
            )
            value.pack(pady=(0, 8))

            self.stats_labels[name] = value

    def update_statistics(self, values, unit, secondary=None):
        """Update statistics for the selected resource."""
        if not values:
            for label in self.stats_labels.values():
                label.config(text="--")

            self.stats_labels["Samples"].config(text="0")
            return

        minimum = min(values)
        maximum = max(values)
        average = sum(values) / len(values)

        if secondary is None:
            minimum_text = f"{minimum:.2f} {unit}"
            maximum_text = f"{maximum:.2f} {unit}"
            average_text = f"{average:.2f} {unit}"

        else:
            second_min = min(secondary)
            second_max = max(secondary)
            second_avg = sum(secondary) / len(secondary)

            minimum_text = f"{minimum:.2f} / {second_min:.2f} {unit}"
            maximum_text = f"{maximum:.2f} / {second_max:.2f} {unit}"
            average_text = f"{average:.2f} / {second_avg:.2f} {unit}"

        self.stats_labels["Minimum"].config(text=minimum_text)
        self.stats_labels["Maximum"].config(text=maximum_text)
        self.stats_labels["Average"].config(text=average_text)
        self.stats_labels["Samples"].config(text=str(len(values)))

    def create_navigation(self):
        """Create graph navigation controls."""
        navigation = tk.Frame(
            self.graph_frame,
            bg=SECTION_COLOR
        )
        navigation.pack(side="bottom", pady=(0, 10))

        options = [
            ("‹", lambda: self.move_view(-1)),
            ("−", lambda: self.zoom_view(1.5)),
            ("+", lambda: self.zoom_view(1 / 1.5)),
            ("›", lambda: self.move_view(1)),
            ("Reset View", self.reset_view)
        ]

        for text, command in options:
            button = tk.Button(
                navigation,
                text=text,
                font=("Segoe UI", 11, "bold"),
                bg=ACCENT_COLOR if text == "Reset View" else BACKGROUND,
                fg="white" if text == "Reset View" else TEXT_COLOR,
                relief="flat",
                cursor="hand2",
                padx=10,
                pady=5,
                command=command
            )
            button.pack(side="left", padx=4)

    def set_view(self, left, right):
        """Keep the visible range within the selected interval."""
        start = mdates.date2num(self.start_time)
        end = mdates.date2num(self.end_time)

        width = right - left

        if width >= end - start:
            left = start
            right = end

        elif left < start:
            left = start
            right = start + width

        elif right > end:
            right = end
            left = end - width

        self.axes.set_xlim(left, right)
        self.canvas.draw_idle()

    def zoom_view(self, factor):
        """Zoom horizontally around the center of the graph."""
        if not self.history:
            return

        left, right = self.axes.get_xlim()

        center = (left + right) / 2
        width = (right - left) * factor

        minimum_width = 5 / 86400
        width = max(width, minimum_width)

        new_left = center - width / 2
        new_right = center + width / 2

        self.set_view(new_left, new_right)

    def move_view(self, direction):
        """Move the visible time interval horizontally."""
        if not self.history:
            return

        left, right = self.axes.get_xlim()

        width = right - left
        shift = width * 0.25 * direction

        self.set_view(left + shift, right + shift)

    def reset_view(self):
        """Restore the original selected time interval."""
        if not self.history:
            return

        self.axes.set_xlim(self.start_time, self.end_time)
        self.canvas.draw_idle()

    def start_drag(self, event):
        """Store the initial position for graph dragging."""
        if not self.history:
            return

        if event.button != 1 or event.inaxes != self.axes:
            return

        left, right = self.axes.get_xlim()
        self.drag_start = (event.x, left, right)

    def drag_view(self, event):
        """Move the graph horizontally while dragging."""
        if self.drag_start is None:
            return

        start_x, left, right = self.drag_start

        width = right - left
        pixels = self.axes.bbox.width

        shift = (start_x - event.x) * width / pixels

        self.set_view(left + shift, right + shift)

    def stop_drag(self, event):
        """Stop dragging the graph."""
        self.drag_start = None

    def handle_gaps(self, timestamps, values):
        """Break graph lines where measurements are missing."""
        new_timestamps = []
        new_values = []

        for i in range(len(timestamps)):
            if i > 0:
                elapsed = timestamps[i] - timestamps[i - 1]

                if elapsed.total_seconds() > 5:
                    new_timestamps.append(timestamps[i])
                    new_values.append(float("nan"))

            new_timestamps.append(timestamps[i])
            new_values.append(values[i])

        return new_timestamps, new_values
