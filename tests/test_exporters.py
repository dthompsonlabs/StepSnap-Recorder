import csv
import json

import pytest

from stepsnap.exporters import FIELD_NAMES, export_all
from stepsnap.steps import Step

STEPS = (
    Step(1, "09:00:01", 1.25, "Button.left", 10, 20, "step_1.png"),
    Step(2, "09:00:03", 3.5, "Button.right", -5, 7, "MISSING_SCREENSHOT"),
)


def test_field_names_stay_compatible_with_version_1():
    assert FIELD_NAMES == (
        "step",
        "time",
        "seconds",
        "action",
        "x",
        "y",
        "screenshot",
        "wiki_entry",
    )


def test_json_and_csv_hold_the_same_records(tmp_path):
    export_all(tmp_path, STEPS)

    records = json.loads((tmp_path / "data.json").read_text(encoding="utf-8"))
    with (tmp_path / "data.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    assert tuple(records[0]) == FIELD_NAMES
    assert [{k: str(v) for k, v in r.items()} for r in records] == rows


def test_training_guide_describes_each_step(tmp_path):
    export_all(tmp_path, STEPS)

    guide = (tmp_path / "training_guide.txt").read_text(encoding="utf-8")

    assert "STEP 1: Left-click at screen position (10, 20)." in guide
    assert "Visual Reference: screenshots/step_1.png" in guide
    assert "STEP 2: Right-click at screen position (-5, 7)." in guide
    assert "Visual Reference: not available" in guide


@pytest.mark.parametrize(
    ("action", "expected"),
    [("Button.left", "Left-click"), ("Button.middle", "Middle-click"), ("Button.x1", "X1-click")],
)
def test_descriptions_name_the_button(action, expected):
    assert Step(1, "", 0, action, 0, 0, "").description.startswith(expected)
