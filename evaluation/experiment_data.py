# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import json
from pathlib import Path


class ExperimentData:
    def __init__(self, path: Path = None):
        self.path = path or Path(__file__).parent / "experiment_data.json"
        self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def section(self, name: str) -> dict:
        return self.data[name]

    def _items(self, name: str, section: dict) -> list:
        return [(name, item) for item in section.get("bars", []) + section.get("points", [])]

    def unverified(self) -> list:
        sections = {k: v for k, v in self.data.items() if isinstance(v, dict)}
        pairs = [pair for k, v in sections.items() for pair in self._items(k, v)]
        return [f"{name}: {item.get('label', item)}" for name, item in pairs if not item.get("verified")]
