"""Write a finished recording as JSON, CSV and a plain-text training guide."""

import csv
import json
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from stepsnap.steps import Step

MISSING_SCREENSHOT = "MISSING_SCREENSHOT"
FIELD_NAMES = ("step", "time", "seconds", "action", "x", "y", "screenshot", "wiki_entry")


def export_all(folder: Path, steps: Sequence[Step]) -> None:
    records = [step.as_record() for step in steps]
    write_json(folder / "data.json", records)
    write_csv(folder / "data.csv", records)
    write_guide(folder / "training_guide.txt", steps)


def write_json(path: Path, records: list[dict]) -> None:
    path.write_text(json.dumps(records, indent=4), encoding="utf-8")


def write_csv(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELD_NAMES)
        writer.writeheader()
        writer.writerows(records)


def write_guide(path: Path, steps: Sequence[Step]) -> None:
    lines = [f"TRAINING DOCUMENT - Generated {datetime.now():%Y-%m-%d %H:%M:%S}", "=" * 40, ""]
    for step in steps:
        has_image = step.screenshot != MISSING_SCREENSHOT
        reference = f"screenshots/{step.screenshot}" if has_image else "not available"
        lines += [f"STEP {step.step}: {step.description}", f"Visual Reference: {reference}", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
