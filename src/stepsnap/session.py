"""One recording: collects clicks, takes screenshots and writes the exports."""

import logging
import shutil
import time
from collections.abc import Callable
from datetime import datetime
from itertools import count
from pathlib import Path
from queue import SimpleQueue
from threading import Thread

from PIL import Image

from stepsnap.capture import grab_around
from stepsnap.exporters import MISSING_SCREENSHOT, export_all
from stepsnap.steps import Step

logger = logging.getLogger(__name__)

Grab = Callable[[int, int], Image.Image]


class RecordingSession:
    """Each click is captured immediately, and its image is saved on a worker thread.

    Capturing later would show the screen after the click took effect, such as a closed menu.
    Saving is left to the worker because the mouse is held up until record_click returns.
    """

    def __init__(self, output_dir: Path, grab: Grab = grab_around, now: datetime | None = None):
        self.folder = create_session_folder(output_dir, now or datetime.now())
        self._grab = grab
        self._started = time.monotonic()
        self._clicks: SimpleQueue = SimpleQueue()
        self._steps: tuple[Step, ...] = ()
        self._is_finished = False
        self._worker = Thread(target=self._process_clicks, daemon=True)
        self._worker.start()

    def record_click(self, x: int, y: int, action: str) -> None:
        elapsed = round(time.monotonic() - self._started, 2)
        clock = datetime.now().strftime("%H:%M:%S")
        try:
            image = self._grab(x, y)
        except Exception:  # platform grab errors vary; losing one image must not lose the step
            logger.exception("Could not capture the screen")
            image = None
        self._clicks.put((x, y, action, clock, elapsed, image))

    def finish(self) -> tuple[Step, ...]:
        """Wait for pending images, write the exports and return the steps."""
        if self._is_finished:
            return self._steps
        self._clicks.put(None)
        self._worker.join()
        if self._steps:
            export_all(self.folder, self._steps)
        else:
            shutil.rmtree(self.folder)
        self._is_finished = True
        return self._steps

    def _process_clicks(self) -> None:
        while (click := self._clicks.get()) is not None:
            x, y, action, clock, elapsed, image = click
            number = len(self._steps) + 1
            screenshot = self._save_screenshot(number, image)
            step = Step(number, clock, elapsed, action, x, y, screenshot)
            self._steps = (*self._steps, step)

    def _save_screenshot(self, number: int, image: Image.Image | None) -> str:
        if image is None:
            return MISSING_SCREENSHOT
        name = f"step_{number}.png"
        try:
            image.save(self.folder / "screenshots" / name)
        except OSError:
            logger.exception("Could not save the screenshot for step %d", number)
            return MISSING_SCREENSHOT
        return name


def create_session_folder(output_dir: Path, now: datetime) -> Path:
    base = f"recording_{now:%Y-%m-%d_%H-%M-%S}"
    for attempt in count(1):
        folder = output_dir / (base if attempt == 1 else f"{base}_{attempt}")
        try:
            folder.mkdir(parents=True)
        except FileExistsError:
            continue
        (folder / "screenshots").mkdir()
        return folder
    raise AssertionError("unreachable")
