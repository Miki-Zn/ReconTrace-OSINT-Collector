from math import nan

import pytest
from pypdf import PdfReader

from recontrace.collectors.metadata_collector import degrees, metadata
from recontrace.fixtures import FOLDER, ROOT, VALID


def row(name):
    return metadata([name]).data["files"][0]


def test_document():
    pdf = row("note.pdf")
    assert pdf["fields"]["Author"] == r"C:\Users\Fixture-07\Drafts"
    assert pdf["fields"]["Creator"] == "Imaginary Editor 4.2"
    assert {"date order", "local path"} <= set(pdf["flags"])
    assert "Synthetic release note" in PdfReader(ROOT / FOLDER / "note.pdf").pages[0].extract_text()


def test_image():
    image = row("card.jpg")["fields"]
    assert image["latitude"] == -0.01 and image["longitude"] == -0.02
    assert image["camera"] == "ExampleCam-Z"


def test_formats():
    assert "location" not in row("proof.tiff")["flags"]
    assert row("proof.tiff")["fields"]["software"] == "MockStudio 8.0"
    assert row("clean.png")["fields"] == {}


@pytest.mark.parametrize("values,hem", [
    ((0, 60, 0), "N"), ((90, 0, 1), "N"), ((nan, 1, 0), "N"),
    ((0, 1, 0), "W"), ((0, 1, -1), "N"), ((0, 1, 60), "N"),
])
def test_bad_location(values, hem):
    with pytest.raises(ValueError):
        degrees(values, hem, True)


def test_positive():
    assert degrees((1, 30, 0), "E", False) == 1.5


def test_bad_fixture_does_not_cancel_batch():
    result = metadata(("broken.pdf", *VALID))
    assert result.status == "PARTIAL"
    assert [r["status"] for r in result.data["files"]] == ["ERROR"] + ["SUCCESS"] * len(VALID)
    assert metadata(["broken.pdf"]).status == "ERROR"


def test_changed_digest(monkeypatch):
    from recontrace.fixtures import DIGESTS
    monkeypatch.setitem(DIGESTS, "card.jpg", "0" * 64)
    assert row("card.jpg")["status"] == "ERROR"


def test_xmp_and_info_separate():
    packet = row("packet.pdf")
    fields = packet["fields"]
    assert packet["xmp"] == "CHECKED"
    assert fields["xmp_author"] == "Fixture Studio" and fields["xmp_producer"] == "Training Press 2.0"
    assert fields["xmp_modified"] > fields["xmp_created"]
    assert fields["modified"] < fields["created"]
    assert row("note.pdf")["xmp"] == "ABSENT"
    assert row("card.jpg")["xmp"] == row("broken.pdf")["xmp"] == "NOT_CHECKED"


def test_unsupported_xmp_retains_info(monkeypatch):
    def unsupported(reader):
        raise ValueError("unreadable packet")
    monkeypatch.setattr(PdfReader, "xmp_metadata", property(unsupported))
    result = metadata(["packet.pdf"])
    assert result.status == "PARTIAL"
    pdf = result.data["files"][0]
    assert pdf["xmp"] == "UNSUPPORTED" and "Author" in pdf["fields"]
