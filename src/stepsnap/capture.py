"""Take the screenshot around a click."""

import sys

from PIL import Image, ImageGrab

HALF_SIZE = 150  # pixels on each side of the click, giving a 300x300 image
PER_MONITOR_AWARE_V2 = -4


def capture_box(x: int, y: int) -> tuple[int, int, int, int]:
    return (x - HALF_SIZE, y - HALF_SIZE, x + HALF_SIZE, y + HALF_SIZE)


def grab_around(x: int, y: int) -> Image.Image:
    # Without all_screens, Windows only captures the main monitor.
    return ImageGrab.grab(bbox=capture_box(x, y), all_screens=True)


def enable_dpi_awareness() -> None:
    """Make click positions and screenshots use the same pixels on scaled displays.

    Must run before the first window is created. Only Windows needs it.
    """
    if sys.platform != "win32":
        return
    import ctypes

    ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(PER_MONITOR_AWARE_V2))
