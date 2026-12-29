"""Choose where recordings are saved."""

import tempfile
from pathlib import Path

FOLDER_NAME = "StepSnap_Recordings"


def is_writable(folder: Path) -> bool:
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=folder):
            return True
    except OSError:
        return False


def find_output_dir() -> Path:
    """Return the Documents recordings folder, or the current folder if that is locked."""
    for folder in (Path.home() / "Documents" / FOLDER_NAME, Path.cwd()):
        if is_writable(folder):
            return folder
    raise PermissionError("StepSnap could not find a folder it can save recordings in.")
