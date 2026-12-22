"""Run the application."""

import ctypes
import tkinter as tk

from gui import GUI, BACKGROUND

ctypes.windll.shcore.SetProcessDpiAwareness(2)

root = tk.Tk()
root.configure(bg=BACKGROUND)

app = GUI(root)
root.mainloop()
