import pytest

from stepsnap import capture, storage


def test_capture_box_is_centred_on_the_click():
    assert capture.capture_box(500, 400) == (350, 250, 650, 550)


def test_capture_box_supports_monitors_left_of_the_main_one():
    assert capture.capture_box(-1000, 100) == (-1150, -50, -850, 250)


def test_grab_covers_every_monitor(monkeypatch):
    calls = {}
    monkeypatch.setattr(capture.ImageGrab, "grab", lambda **kwargs: calls.update(kwargs))

    capture.grab_around(3000, 200)

    assert calls == {"bbox": (2850, 50, 3150, 350), "all_screens": True}


def test_output_dir_defaults_to_documents(tmp_path, monkeypatch):
    monkeypatch.setattr(storage.Path, "home", lambda: tmp_path)

    assert storage.find_output_dir() == tmp_path / "Documents" / "StepSnap_Recordings"


def test_output_dir_falls_back_to_the_current_folder(tmp_path, monkeypatch):
    (tmp_path / "Documents").write_text("a file, so the folder cannot be created")
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.setattr(storage.Path, "home", lambda: tmp_path)
    monkeypatch.chdir(work)

    assert storage.find_output_dir() == work


def test_reports_when_nowhere_is_writable(monkeypatch):
    monkeypatch.setattr(storage, "is_writable", lambda folder: False)

    with pytest.raises(PermissionError):
        storage.find_output_dir()
