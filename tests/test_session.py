import json
import threading
from datetime import datetime

import pytest
from PIL import Image

from stepsnap.session import MISSING_SCREENSHOT, RecordingSession

LEFT = "Button.left"


def fake_grab(x, y):
    return Image.new("RGB", (300, 300), "white")


@pytest.fixture
def session(tmp_path):
    session = RecordingSession(tmp_path, grab=fake_grab)
    yield session
    session.finish()


def test_clicks_become_numbered_steps_with_screenshots(session):
    session.record_click(10, 20, LEFT)
    session.record_click(-30, 40, "Button.right")

    steps = session.finish()

    assert [(s.step, s.x, s.y, s.action) for s in steps] == [
        (1, 10, 20, LEFT),
        (2, -30, 40, "Button.right"),
    ]
    assert (session.folder / "screenshots" / "step_1.png").is_file()
    assert (session.folder / "screenshots" / "step_2.png").is_file()


def test_finish_writes_all_exports(session):
    session.record_click(1, 2, LEFT)

    session.finish()

    names = {p.name for p in session.folder.iterdir()}
    assert names == {"data.json", "data.csv", "training_guide.txt", "screenshots"}
    assert len(json.loads((session.folder / "data.json").read_text("utf-8"))) == 1


def test_the_screen_is_captured_before_the_click_is_released_to_the_app(tmp_path):
    captured = []

    def recording_grab(x, y):
        captured.append((x, y))
        return fake_grab(x, y)

    session = RecordingSession(tmp_path, grab=recording_grab)
    session.record_click(1, 2, LEFT)

    assert captured == [(1, 2)]
    session.finish()


def test_recording_a_click_does_not_wait_for_the_file_to_be_saved(tmp_path):
    release = threading.Event()

    class SlowImage:
        def save(self, path):
            assert release.wait(5)
            path.touch()

    session = RecordingSession(tmp_path, grab=lambda x, y: SlowImage())
    session.record_click(1, 1, LEFT)  # would block here if saved inline
    release.set()

    assert session.finish()[0].screenshot == "step_1.png"


def test_unsaved_screenshot_keeps_the_step(tmp_path):
    class UnsavableImage:
        def save(self, path):
            raise OSError("disk full")

    session = RecordingSession(tmp_path, grab=lambda x, y: UnsavableImage())
    session.record_click(1, 1, LEFT)

    assert session.finish()[0].screenshot == MISSING_SCREENSHOT


def test_failed_screenshot_keeps_the_step(tmp_path):
    def broken_grab(x, y):
        raise OSError("screen grab failed")

    session = RecordingSession(tmp_path, grab=broken_grab)
    session.record_click(1, 1, LEFT)

    assert session.finish()[0].screenshot == MISSING_SCREENSHOT


def test_empty_session_leaves_no_folder(tmp_path):
    session = RecordingSession(tmp_path, grab=fake_grab)

    assert session.finish() == ()
    assert list(tmp_path.iterdir()) == []


def test_finish_twice_returns_the_same_steps(session):
    session.record_click(1, 1, LEFT)

    assert session.finish() == session.finish()


def test_clicks_after_finish_are_ignored(session):
    session.record_click(1, 1, LEFT)
    session.finish()
    session.record_click(2, 2, LEFT)

    assert len(session.finish()) == 1


def test_sessions_started_in_the_same_second_do_not_share_a_folder(tmp_path):
    now = datetime(2026, 1, 2, 3, 4, 5)
    first = RecordingSession(tmp_path, grab=fake_grab, now=now)
    second = RecordingSession(tmp_path, grab=fake_grab, now=now)

    assert first.folder.name == "recording_2026-01-02_03-04-05"
    assert second.folder != first.folder
    first.finish()
    second.finish()
