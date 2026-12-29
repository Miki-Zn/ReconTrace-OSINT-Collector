import json
from html.parser import HTMLParser
from pathlib import Path

import pytest

from recontrace.exporters import render
from recontrace.fixtures import VALID
from recontrace.pipeline import run

ROOT = Path(__file__).resolve().parents[1]


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        assert tag not in ("iframe", "embed", "object", "base", "form")
        for key, value in attrs:
            assert not key.startswith("on")
            if key in ("href", "src"):
                assert value in {"README.md", "examples/diff.html", "examples/diff.json", *(
                    f"examples/{case}/dossier.{ext}" for case in ("draft", "partial")
                    for ext in ("json", "md", "html")
                )}
                assert (ROOT / value).is_file()
                self.links.append(value)


def test_landing_page_links():
    page = LocalLinks()
    page.feed((ROOT / "START_HERE.html").read_text(encoding="utf-8"))
    assert len(set(page.links)) == 9


@pytest.mark.parametrize("name,case,trouble", [
    ("draft", "draft.invalid", False), ("partial", "reviewed.invalid", True),
])
def test_examples_match_fresh_data(name, case, trouble):
    folder = ROOT / "examples" / name
    saved = json.loads((folder / "dossier.json").read_text(encoding="utf-8"))
    result = run(case, (*VALID, "broken.pdf") if trouble else VALID, trouble)
    result.started_utc = saved["started_utc"]
    result.python_version = saved["python_version"]  # Recorded builder, not the test runner.
    for file, text in render(result, trouble).items():
        assert (folder / file).read_text(encoding="utf-8") == text
        if file.endswith(".html"):
            page = LocalLinks()
            page.feed(text)
            assert not page.links
