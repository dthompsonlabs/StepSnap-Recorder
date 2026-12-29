"""The StepSnap window."""

import logging
import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from threading import Event
from tkinter import messagebox

from stepsnap.capture import grab_around
from stepsnap.listeners import InputListeners
from stepsnap.session import Grab, RecordingSession

logger = logging.getLogger(__name__)

BACKGROUND = "#1e1e1e"
TEXT = "#ffffff"
MUTED_TEXT = "#cccccc"
ACCENT = "#007acc"
RECORDING = "#d13438"
IDLE = "gray"
FONT = "Segoe UI"
HOTKEY_POLL_MS = 100


class StepSnapApp:
    def __init__(
        self,
        root: tk.Tk,
        output_dir: Path,
        listeners_factory: Callable = InputListeners,
        grab: Grab = grab_around,
    ):
        self.root = root
        self.output_dir = output_dir
        self.listeners_factory = listeners_factory
        self.grab = grab
        self.session: RecordingSession | None = None
        self.listeners: InputListeners | None = None
        self.window_bounds: tuple[int, int, int, int] | None = None
        self._stop_requested = Event()

        self._build_window()
        root.bind("<Configure>", self._update_bounds)
        root.bind("<Map>", self._update_bounds)
        root.bind("<Unmap>", self._clear_bounds)
        root.protocol("WM_DELETE_WINDOW", self.close)

    @property
    def is_recording(self) -> bool:
        return self.session is not None

    def toggle_recording(self) -> None:
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self) -> None:
        self._stop_requested.clear()
        try:
            self.session = RecordingSession(self.output_dir, grab=self.grab)
            self.listeners = self.listeners_factory(self._on_click, self._stop_requested.set)
            self.listeners.start()
        except Exception as error:  # input libraries raise different errors per platform
            logger.exception("Could not start recording")
            self._abandon_recording()
            messagebox.showerror("Could not start recording", str(error), parent=self.root)
            return
        self._show_recording()
        self.root.after(HOTKEY_POLL_MS, self.poll_hotkey)

    def stop_recording(self) -> None:
        session = self._end_capture()
        if session is None:
            return
        try:
            steps = session.finish()
        except OSError as error:
            logger.exception("Could not save the recording")
            messagebox.showerror(
                "Could not save the recording",
                f"{error}\n\nScreenshots taken so far are in:\n{session.folder}",
                parent=self.root,
            )
            return
        if steps:
            message = f"{len(steps)} step(s) saved in:\n{session.folder}"
            messagebox.showinfo("Recording saved", message, parent=self.root)
        else:
            messagebox.showwarning("Nothing recorded", "No clicks were recorded.", parent=self.root)

    def poll_hotkey(self) -> None:
        """Act on the stop hotkey here, on the window's own thread."""
        if not self.is_recording:
            return
        if self._stop_requested.is_set():
            self.stop_recording()
        else:
            self.root.after(HOTKEY_POLL_MS, self.poll_hotkey)

    def close(self) -> None:
        if self.is_recording:
            self.stop_recording()
        self.root.destroy()

    def _on_click(self, x: int, y: int, action: str) -> None:
        # Runs on the listener thread: read plain attributes only, never the window.
        session, bounds = self.session, self.window_bounds
        if session is None or (bounds and contains(bounds, x, y)):
            return
        session.record_click(x, y, action)

    def _end_capture(self) -> RecordingSession | None:
        session, listeners = self.session, self.listeners
        self.session = self.listeners = None
        if listeners:
            listeners.stop()
        self._show_ready()
        return session

    def _abandon_recording(self) -> None:
        session = self._end_capture()
        if session is None:
            return
        try:
            session.finish()
        except OSError:
            logger.exception("Could not clean up %s", session.folder)

    def _update_bounds(self, _event: tk.Event) -> None:
        root = self.root
        self.window_bounds = (
            root.winfo_x(),
            root.winfo_y(),
            root.winfo_rootx() + root.winfo_width(),
            root.winfo_rooty() + root.winfo_height(),
        )

    def _clear_bounds(self, event: tk.Event) -> None:
        if event.widget is self.root:
            self.window_bounds = None

    def _show_recording(self) -> None:
        self.status.config(text="RECORDING", fg=RECORDING)
        self.indicator.itemconfig(self.indicator_dot, fill=RECORDING)
        self.button.config(text="STOP", bg=RECORDING, activebackground=RECORDING)

    def _show_ready(self) -> None:
        self.status.config(text="READY", fg=TEXT)
        self.indicator.itemconfig(self.indicator_dot, fill=IDLE)
        self.button.config(text="START RECORDING", bg=ACCENT, activebackground=ACCENT)

    def _build_window(self) -> None:
        self.root.title("StepSnap Recorder")
        self.root.configure(bg=BACKGROUND)
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)
        frame = tk.Frame(self.root, bg=BACKGROUND, padx=30, pady=20)
        frame.pack()

        self.status = tk.Label(frame, bg=BACKGROUND, font=(FONT, 14, "bold"))
        self.status.pack()
        self._add_note(frame, f"Saving to: {self.output_dir.name}")

        self.indicator = tk.Canvas(frame, width=20, height=20, bg=BACKGROUND, highlightthickness=0)
        self.indicator_dot = self.indicator.create_oval(2, 2, 18, 18, outline="")
        self.indicator.pack(pady=5)

        self.button = tk.Button(
            frame,
            command=self.toggle_recording,
            fg=TEXT,
            activeforeground=TEXT,
            font=(FONT, 10, "bold"),
            relief="flat",
            width=24,
            pady=10,
        )
        self.button.pack(fill=tk.X, pady=10)
        self._add_note(frame, "Press Ctrl+Alt+S to stop from anywhere")
        self._show_ready()

    def _add_note(self, frame: tk.Frame, text: str) -> None:
        tk.Label(frame, text=text, bg=BACKGROUND, fg=MUTED_TEXT, font=(FONT, 8)).pack(pady=5)


def contains(bounds: tuple[int, int, int, int], x: int, y: int) -> bool:
    left, top, right, bottom = bounds
    return left <= x < right and top <= y < bottom
