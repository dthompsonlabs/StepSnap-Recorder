"""The data recorded for one click."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Step:
    step: int
    time: str
    seconds: float
    action: str
    x: int
    y: int
    screenshot: str

    @property
    def description(self) -> str:
        button = self.action.removeprefix("Button.").capitalize()
        return f"{button}-click at screen position ({self.x}, {self.y})."

    def as_record(self) -> dict:
        """Return the exported form. Field names are relied on by importers such as n8n."""
        return {**asdict(self), "wiki_entry": self.description}
