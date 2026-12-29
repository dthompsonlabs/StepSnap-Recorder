# StepSnap Recorder

[![CI](https://github.com/dthompsonlabs/StepSnap-Recorder/actions/workflows/ci.yml/badge.svg)](https://github.com/dthompsonlabs/StepSnap-Recorder/actions/workflows/ci.yml)

StepSnap records a task as you do it. Every mouse click becomes a numbered step with a
screenshot, and you get a training guide plus JSON and CSV files for automation tools.

Everything stays on your computer. StepSnap makes no network connections.

![The StepSnap window, ready and recording](docs/window.png)

## Install

You need Python 3.10 or newer.

```bash
pip install git+https://github.com/dthompsonlabs/StepSnap-Recorder.git
```

On Linux you may also need Tk, for example `sudo apt install python3-tk`.

## Use

1. Run `stepsnap`.
2. Click **START RECORDING** and do your task as usual.
3. Click **STOP**, or press `Ctrl+Alt+S` from any app.

Clicks on the StepSnap window itself are not recorded. Closing the window while recording
saves what you have so far.

## What you get

Recordings are saved in `Documents/StepSnap_Recordings`. If that folder is locked, StepSnap
uses the folder you started it from.

```text
recording_2026-01-31_09-15-00/
├── training_guide.txt
├── data.json
├── data.csv
└── screenshots/
    ├── step_1.png
    └── step_2.png
```

Each screenshot is 300×300 pixels, centered on the click:

![Example screenshot of a click on a Save customer button](docs/example-step.png)

`data.json` and `data.csv` hold the same fields, ready to import into tools such as n8n:

| Field | Example | Meaning |
|---|---|---|
| `step` | `1` | Step number |
| `time` | `09:15:04` | Time of the click |
| `seconds` | `3.52` | Seconds since recording started |
| `action` | `Button.left` | Mouse button |
| `x`, `y` | `871`, `533` | Screen position in pixels |
| `screenshot` | `step_1.png` | File name, or `MISSING_SCREENSHOT` if the capture failed |
| `wiki_entry` | `Left-click at screen position (871, 533).` | Readable description |

## Privacy

Screenshots show whatever is around your pointer, which can include names, messages or
account details. **Review the `screenshots` folder before you share a recording.**
StepSnap records mouse clicks only. It listens for the stop hotkey while recording, but
never saves what you type.

## Limits

- **Linux on Wayland:** Wayland blocks apps from watching clicks in other windows. Use an
  X11 session.
- **macOS:** not supported or tested.
- **Apps running as administrator (Windows):** clicks in them are only seen if StepSnap
  also runs as administrator.

## Develop

```bash
git clone https://github.com/dthompsonlabs/StepSnap-Recorder.git
cd StepSnap-Recorder
python -m venv .venv
.venv\Scripts\activate        # Linux: source .venv/bin/activate
pip install -e ".[dev]"

pytest
ruff check . && ruff format --check .
python -m build
```

Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
