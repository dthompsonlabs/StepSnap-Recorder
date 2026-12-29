# Changelog

## 2.0.0 - 2026-12-28

### Fixed

- Recording failed to start because of a misspelled pynput class name.
- Clicks on a second monitor produced blank screenshots.
- Click positions and screenshots could disagree on scaled Windows displays.
- The stop hotkey updated the window from the wrong thread.
- Saving screenshots held up the mouse. Only the capture itself does now.
- Clicking STOP was recorded as a step.
- Closing the window while recording lost the recording.
- A failed start left StepSnap stuck in the recording state.
- Recordings with no clicks left an empty folder behind.

### Changed

- StepSnap is now an installable package. Start it with `stepsnap` instead of
  `python stepsnap.py`.
- `wiki_entry` text is easier to read, for example "Left-click at screen position (10, 20)."
  Field names in `data.json` and `data.csv` are unchanged.
- Requires Python 3.10 or newer.

### Added

- Automated tests on Windows and Linux.
- MIT license.

## 1.1.0 - 2026-02-15

- Recordings are saved in a writable folder chosen automatically.

## 1.0.0 - 2026-02-15

- First version.
