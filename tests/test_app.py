"""Tests that drive the real window with fake input listeners."""

import contextlib
import tkinter as tk

import pytest
from PIL import Image

from stepsnap import app as app_module
from stepsnap.app import StepSnapApp

LEFT = "Button.left"


class FakeListeners:
    def __init__(self, on_click, on_stop_hotkey):
        self.on_click = on_click
        self.on_stop_hotkey = on_stop_hotkey
        self.running = False

    def start(self):
        self.running = True

    def stop(self):
        self.running = False


class BrokenListeners(FakeListeners):
    def start(self):
        raise RuntimeError("no input access")


@pytest.fixture
def dialogs(monkeypatch):
    shown = []
    for name in ("showinfo", "showwarning", "showerror"):
        monkeypatch.setattr(
            app_module.messagebox, name, lambda *args, _name=name, **kw: shown.append(_name)
        )
    return shown


@pytest.fixture
def root():
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"no display: {error}")
    yield root
    with contextlib.suppress(tk.TclError):  # the test may have closed the window itself
        root.destroy()


@pytest.fixture
def app(root, tmp_path, dialogs):
    app = StepSnapApp(
        root,
        tmp_path,
        listeners_factory=FakeListeners,
        grab=lambda x, y: Image.new("RGB", (300, 300)),
    )
    root.update()
    return app


def outside(app):
    left, top, right, bottom = app.window_bounds
    return right + 50, bottom + 50


def inside(app):
    left, top, right, bottom = app.window_bounds
    return (left + right) // 2, (top + bottom) // 2


def test_records_and_saves(app, tmp_path, dialogs):
    app.toggle_recording()
    app.listeners.on_click(*outside(app), LEFT)
    app.toggle_recording()

    assert len(list(tmp_path.glob("recording_*/data.json"))) == 1
    assert dialogs == ["showinfo"]
    assert not app.is_recording


def test_ignores_clicks_on_its_own_window(app, tmp_path, dialogs):
    app.toggle_recording()
    app.listeners.on_click(*inside(app), LEFT)
    app.toggle_recording()

    assert list(tmp_path.iterdir()) == []
    assert dialogs == ["showwarning"]


def test_hotkey_stops_from_the_ui_loop_not_the_listener_thread(app, root):
    app.toggle_recording()
    app.listeners.on_click(*outside(app), LEFT)

    app.listeners.on_stop_hotkey()
    assert app.is_recording  # only requested so far

    app.poll_hotkey()
    assert not app.is_recording


def test_failed_start_rolls_back(app, tmp_path, dialogs):
    app.listeners_factory = BrokenListeners

    app.toggle_recording()

    assert not app.is_recording
    assert dialogs == ["showerror"]
    assert list(tmp_path.iterdir()) == []
    assert app.button["text"] == "START RECORDING"


def test_closing_the_window_saves_the_recording(app, tmp_path):
    app.toggle_recording()
    app.listeners.on_click(*outside(app), LEFT)

    app.close()

    assert len(list(tmp_path.glob("recording_*/data.json"))) == 1


def test_save_failure_is_reported(app, dialogs, monkeypatch):
    app.toggle_recording()

    def fail():
        raise OSError("disk full")

    monkeypatch.setattr(app.session, "finish", fail)
    app.toggle_recording()

    assert dialogs == ["showerror"]
    assert not app.is_recording
