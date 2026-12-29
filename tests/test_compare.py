from copy import deepcopy
import json

import pytest

from recontrace import cli, compare, policy
from recontrace.exporters import snapshot
from recontrace.exporters.html_exporter import comparison_html
from recontrace.fixtures import VALID
from recontrace.pipeline import run


def test_identical_and_field_delta():
    old = snapshot(run(names=("card.jpg",)))
    assert not compare.compare(old, old)["changes"]
    new = deepcopy(old)
    fields = new["results"][3]["data"]["files"][0]["fields"]
    fields.pop("software")
    fields["Creator"] = "Example"
    fields["camera"] = "Other"
    changes = compare.compare(old, new)["changes"]
    assert {r[0] for r in changes} == {"Added", "Removed", "Changed"}


@pytest.mark.parametrize("reverse", [True, False])
def test_private_diff(reverse):
    case = run("draft.invalid", VALID)
    docs = [snapshot(case), snapshot(case, True)]
    diff = compare.compare(*docs[::(-1 if reverse else 1)])
    assert diff["mask_values"]
    assert all(row[0] == "Masked" for row in diff["changes"])
    for value in ("Fixture Studio", "ExampleCam-Z", "Fixture-07", "Training Press", "-0.01"):
        assert value not in json.dumps(diff) + comparison_html(diff)


def test_missing_source():
    docs = [snapshot(run("draft.invalid", timeout=t)) for t in (False, True)]
    changes = compare.compare(*docs)["changes"]
    assert {row[0] for row in changes} == {"Status", "Unknown"}
    assert "preview." not in json.dumps(changes)


def test_local_cli(tmp_path, monkeypatch, capsys):
    for module in (cli, compare):
        monkeypatch.setattr(module, "ROOT", tmp_path)
    assert cli.main(["--domain", "draft.invalid", "--output-dir", "left"]) == 0
    assert cli.main(["--domain", "reviewed.invalid", "--output-dir", "right"]) == 0
    assert cli.main(["--diff", "left", "right", "--output-dir", "delta"]) == 0
    assert cli.main(["--diff", "left", "right", "--output-dir", "delta"]) == 2
    assert cli.main(["--diff", "left", "missing"]) == 2
    capsys.readouterr()
    assert cli.main(["--list"]) == 0
    result = capsys.readouterr().out
    assert "left" in result and "right" in result and "delta" not in result
    saved = json.loads((tmp_path / "reports/delta/diff.json").read_text(encoding="utf-8"))
    assert saved == compare.compare(compare.read_report("left"), compare.read_report("right"))
    assert "Snapshot changes" in (tmp_path / "reports/delta/diff.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("limit,tags", [(True, []), (0, []), (366, []), (10, ["unknown"]), (2, ["camera"]*2)])
def test_bad_policy(limit, tags):
    with pytest.raises(ValueError):
        policy.validate({"recent_days": limit, "sensitive_tags": tags})


def test_policy(monkeypatch):
    import recontrace.pipeline as pipeline
    monkeypatch.setattr(pipeline, "read_policy", lambda: ({"recent_days": 5, "sensitive_tags": ["camera"]}, "0" * 64))
    results = run("draft.invalid", ("card.jpg",)).results
    assert not results[2].observations
    assert results[3].data["files"][0]["flags"] == ["device model"]


def test_bundled_comparison():
    from recontrace.fixtures import ROOT
    folder = ROOT / "examples"
    docs = [compare.normalize(json.loads((folder / case / "dossier.json").read_text(encoding="utf-8")))
            for case in ("draft", "partial")]
    diff = compare.compare(*docs)
    assert diff == json.loads((folder / "diff.json").read_text(encoding="utf-8"))
    assert comparison_html(diff) == (folder / "diff.html").read_text(encoding="utf-8")
