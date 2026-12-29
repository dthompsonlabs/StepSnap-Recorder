"""System-wide mouse and hotkey listeners.

Callbacks run on listener threads, so they must not touch the window.
"""

from collections.abc import Callable
from threading import Thread

STOP_HOTKEY = "<ctrl>+<alt>+s"
READY_TIMEOUT_SECONDS = 5


class InputListeners:
    def __init__(
        self,
        on_click: Callable[[int, int, str], None],
        on_stop_hotkey: Callable[[], None],
    ):
        self._on_click = on_click
        self._on_stop_hotkey = on_stop_hotkey
        self._active: tuple = ()

    def start(self) -> None:
        # Imported here because pynput fails on import when there is no display.
        from pynput import keyboard, mouse

        listeners = (
            mouse.Listener(on_click=self.handle_click),
            keyboard.GlobalHotKeys({STOP_HOTKEY: self._on_stop_hotkey}),
        )
        for listener in listeners:
            listener.start()
            wait_until_ready(listener)
            self._active = (*self._active, listener)

    def stop(self) -> None:
        for listener in self._active:
            listener.stop()
        self._active = ()

    def handle_click(self, x: int, y: int, button: object, pressed: bool, *_: object) -> None:
        if pressed:
            self._on_click(int(x), int(y), str(button))


def wait_until_ready(listener) -> None:
    """Wait for a listener, which never becomes ready if its thread failed to set up."""
    waiter = Thread(target=listener.wait, daemon=True)
    waiter.start()
    waiter.join(READY_TIMEOUT_SECONDS)
    if waiter.is_alive():
        raise RuntimeError("StepSnap could not start listening for mouse clicks or the hotkey.")
