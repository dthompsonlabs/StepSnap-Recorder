"""Checks against the real pynput, which fakes would hide (the v1.1 crash)."""

import threading

import pytest

pytest.importorskip("pynput.keyboard", exc_type=ImportError)

from stepsnap import listeners as listeners_module
from stepsnap.listeners import InputListeners


def test_real_listeners_start_and_stop():
    listeners = InputListeners(lambda x, y, action: None, lambda: None)

    listeners.start()
    listeners.stop()


def test_only_button_presses_are_reported():
    clicks = []
    listeners = InputListeners(lambda *click: clicks.append(click), lambda: None)

    listeners.handle_click(1, 2, "Button.left", True)
    listeners.handle_click(1, 2, "Button.left", False)

    assert clicks == [(1, 2, "Button.left")]


def test_a_listener_that_never_becomes_ready_is_an_error(monkeypatch):
    class StuckListener:
        def wait(self):
            threading.Event().wait(1)

    monkeypatch.setattr(listeners_module, "READY_TIMEOUT_SECONDS", 0.05)

    with pytest.raises(RuntimeError):
        listeners_module.wait_until_ready(StuckListener())
