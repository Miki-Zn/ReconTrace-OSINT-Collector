import pytest

from recontrace.collectors.base import isolated
from recontrace.pipeline import run


def test_exercise_contrast():
    draft, reviewed = (run(case).results for case in ("draft.invalid", "reviewed.invalid"))
    assert draft[0].data["DMARC"] == "absent"
    assert reviewed[0].data["DMARC"] == "present / reject"
    assert draft[0].data["SPF"] == "present / deny all"
    assert draft[2].data["age_days"] == 5
    assert reviewed[2].data["age_days"] > 30
    assert draft[3].status == draft[4].status == "SKIPPED"


def test_certificate_labels():
    data = run("draft.invalid").results[1].data
    assert len(data["entries"]) == 4
    assert data["labels"] == ["preview.draft.invalid", "www.draft.invalid"]


def test_failure_isolation():
    dossier = run("draft.invalid", ("card.jpg",), True)
    assert dossier.status == "PARTIAL"
    assert [r.status for r in dossier.results] == ["SUCCESS", "ERROR", "SUCCESS", "SUCCESS", "SKIPPED"]
    assert not dossier.results[1].data


def test_no_error_text_leak():
    def fail():
        raise ValueError("fixture secret")
    result = isolated("Fake", True, fail)
    assert result.status == "ERROR" and "secret" not in result.detail


def test_files_only():
    result = run(names=("note.pdf",))
    assert result.status == "SUCCESS"
    assert all(r.status == "SKIPPED" for r in result.results if r.name != "Metadata")


def test_unknown():
    with pytest.raises(ValueError):
        run("other.invalid")
    with pytest.raises(ValueError):
        run(names=("../other.pdf",))
