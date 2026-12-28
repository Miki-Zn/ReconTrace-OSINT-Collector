import json

import pytest

from recontrace import cli
from recontrace.exporters import render
from recontrace.fixtures import VALID
from recontrace.pipeline import run


def test_partial():
    reports = render(run("draft.invalid", VALID, True))
    obj = json.loads(reports["dossier.json"])
    assert obj["results"][1]["status"] == "ERROR"
    assert obj["started_utc"].endswith("+00:00")
    for body in reports.values():
        for item in ("PARTIAL", "Simulated timeout", "note.pdf", "date order", "SYNTHETIC"):
            assert item in body
        assert "www.draft.invalid" not in body


def test_redaction_without_mutation():
    dossier = run("draft.invalid", VALID)
    for body in render(dossier, True).values():
        assert "withheld" in body and "location" in body
        for field in ("-0.01", "-0.02", "Fixture-07", "ExampleCam-Z", "MockStudio"):
            assert field not in body
    assert "Fixture-07" in render(dossier)["dossier.json"]


def test_escape():
    dossier = run("reviewed.invalid")
    dossier.results[0].observations.append("<script>demo</script>|foo\nbar")
    reports = render(dossier)
    assert "<script>demo" not in reports["dossier.html"]
    assert r"\|foo bar" in reports["dossier.md"]


@pytest.mark.parametrize("args", [
    [], ["--domain", "other.invalid"], ["--file", "../note.pdf"], ["--dir", "."],
    ["--simulate-timeout", "--dir", "tests/fixtures"], ["--include-broken"],
    ["--domain", "draft.invalid", "--output-dir", "../elsewhere"],
    ["--domain", "reviewed.invalid", "--output-dir", "NUL"],
    ["--domain", "reviewed.invalid", "--output-dir", r"\\no-share\folder"],
])
def test_bad_arguments(args):
    with pytest.raises(SystemExit) as exc:
        cli.main(args)
    assert exc.value.code == 2


def test_combined_and_no_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    args = ["--domain", "draft.invalid", "--file", "tests/fixtures/note.pdf", "--output-dir", "case1"]
    assert cli.main(args) == 0
    directory = tmp_path / "reports" / "case1"
    assert sorted(p.suffix for p in directory.iterdir()) == [".html", ".json", ".md"]
    saved = (directory / "dossier.json").read_bytes()
    assert cli.main([*args, "--redact"]) == 2
    assert (directory / "dossier.json").read_bytes() == saved


def test_batch_exit(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    assert cli.main(["--dir", "tests/fixtures", "--include-broken", "--output-dir", "broken"]) == 1
    assert "PARTIAL" in (tmp_path / "reports/broken/dossier.md").read_text()


@pytest.mark.parametrize("case,files,timeout,redact", [
    ("draft.invalid", VALID, False, False),
    ("reviewed.invalid", (*VALID, "broken.pdf"), True, True),
    (None, ("broken.pdf",), False, True),
    ("reviewed.invalid", (), False, False),
    (None, ("packet.pdf",), False, True),
])
def test_contract(case, files, timeout, redact):
    from recontrace.compare import validate
    validate(json.loads(render(run(case, files, timeout), redact)["dossier.json"]))


def test_schema_and_negative_cases():
    from copy import deepcopy
    from pathlib import Path
    from jsonschema import Draft202012Validator
    from recontrace.compare import validate
    path = Path(__file__).resolve().parents[1] / "recontrace/dossier.schema.json"
    Draft202012Validator.check_schema(json.loads(path.read_text(encoding="utf-8")))
    doc = json.loads(render(run("draft.invalid", VALID), True)["dossier.json"])
    for mutate in [
        lambda d: d.update(extra=True),
        lambda d: d.pop("started_utc"),
        lambda d: d.update(status="GREEN"),
        lambda d: d["results"].pop(),
        lambda d: d["results"][0]["data"]["records"].pop("MX"),
        lambda d: d["results"][3]["data"]["files"][0]["fields"].update(camera="leak"),
        lambda d: d["results"][3]["data"]["files"][0].update(xmp="MAYBE"),
    ]:
        invalid = deepcopy(doc)
        mutate(invalid)
        with pytest.raises(ValueError):
            validate(invalid)
