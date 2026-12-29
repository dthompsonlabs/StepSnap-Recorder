"""Start StepSnap with `stepsnap` or `python -m stepsnap`."""

import logging
import tkinter as tk
from tkinter import messagebox

from stepsnap.app import StepSnapApp
from stepsnap.capture import enable_dpi_awareness
from stepsnap.storage import find_output_dir


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    enable_dpi_awareness()
    root = tk.Tk()
    try:
        output_dir = find_output_dir()
    except PermissionError as error:
        messagebox.showerror("StepSnap Recorder", str(error))
        root.destroy()
        return
    StepSnapApp(root, output_dir)
    root.mainloop()


if __name__ == "__main__":
    main()
