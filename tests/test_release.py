from base64 import b64encode
from hashlib import sha256
import json
import re
import sys
from types import SimpleNamespace

import pytest

from recontrace import __version__, cli, compare, fixtures, policy
from recontrace.exporters import render, snapshot
from recontrace.exporters.html_exporter import comparison_html
from recontrace.pipeline import run


@pytest.fixture
def local(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path / "reports"


def test_list_diagnostics(local, capsys):
    assert cli.main(["--list"]) == 2
    assert "Missing reports/" in capsys.readouterr().err
    local.mkdir()
    assert cli.main(["--list"]) == 2
    assert "No valid snapshots" in capsys.readouterr().err
    assert cli.main(["--diff", "gone", "other"]) == 2
    assert "'gone' not found" in capsys.readouterr().err


@pytest.mark.parametrize("data", [b"{", b'{"schema":"future"}', b"\xff", b'{"schema":"recontrace.training.v1"}'])
def test_bad_input(local, capsys, data):
    path = local / "bad"
    path.mkdir(parents=True)
    (path / "dossier.json").write_bytes(data)
    for args in (["--list"], ["--diff", "bad", "second"]):
        assert cli.main(args) == 2
        assert "'bad' failed JSON/schema validation" in capsys.readouterr().err


def test_verbose_and_suffix(local, capsys):
    args = ["--domain", "draft.invalid", "--output-dir", "case"]
    assert cli.main([*args, "--verbose"]) == 0
    err = capsys.readouterr().err
    for term in ("Python", "Pillow", "jsonschema", "pypdf", "policy.json", "Collecting", "Rendering"):
        assert term in err
    assert cli.main(args) == 2
    assert "already exists" in capsys.readouterr().err
    assert cli.main([*args, "--auto-suffix"]) == 0
    assert (local / "case-1/dossier.json").is_file()
    assert cli.main(["--diff", "case", "case-1", "--output-dir", "case", "--auto-suffix"]) == 0
    assert (local / "case-2/diff.json").is_file()


def test_provenance_no_path():
    info = snapshot(run("draft.invalid"))
    compare.validate(info)
    assert info["schema_version"] == "1.2"
    assert info["python_version"] == sys.version.split()[0]
    assert info["package_version"] == __version__
    assert info["policy_sha256"] == sha256(policy.PATH.read_bytes()).hexdigest()
    assert str(policy.PATH.parent) not in str(info)
    info.pop("policy_sha256")
    with pytest.raises(ValueError):
        compare.validate(info)


@pytest.mark.parametrize("name", ["..", "../outside", r"..\other", "/tmp", "a/b", r"C:\demo", r"\\dummy\dir"])
def test_scoped_labels(local, name):
    with pytest.raises(SystemExit) as exc:
        cli.main(["--diff", name, "right"])
    assert exc.value.code == 2
    with pytest.raises(ValueError):
        fixtures.sample(name)
    assert not local.exists()


def test_sizes(local, monkeypatch):
    folder = local / "oversize"
    folder.mkdir(parents=True)
    (folder / "dossier.json").write_bytes(b" " * (compare.LIMIT + 1))
    with pytest.raises(ValueError, match="512 KiB"):
        compare.read_report("oversize")
    monkeypatch.setattr(fixtures, "SAMPLES", folder)
    (folder / "note.pdf").write_bytes(b"x" * (fixtures.MAX_SAMPLE + 1))
    with pytest.raises(ValueError, match="Unexpected file"):
        fixtures.sample("note.pdf")


def test_windows_reparse_marker():
    entry = SimpleNamespace(st_mode=0, st_file_attributes=1024)
    assert fixtures.redirected(SimpleNamespace(lstat=lambda: entry))


def link_directory(link, target):
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError as exc:
        if getattr(exc, "winerror", None) != 1314:
            raise
        # A local NTFS junction is also a reparse point; no elevated rights required.
        from _winapi import CreateJunction
        CreateJunction(str(target), str(link))


def test_redirected_paths(local, monkeypatch):
    other = local.parent / "other"
    other.mkdir()
    local.mkdir()
    link_directory(local / "alias", other)
    with pytest.raises(ValueError, match="Redirected"):
        compare.read_report("alias")
    monkeypatch.setattr(fixtures, "SAMPLES", local / "alias")
    with pytest.raises(ValueError, match="Redirected"):
        fixtures.sample("note.pdf")
    monkeypatch.setattr(cli, "ROOT", other)
    (local / "safe").mkdir()
    link_directory(other / "reports", local / "safe")
    assert cli.main(["--domain", "draft.invalid", "--output-dir", "trap"]) == 2
    assert not (local / "safe/trap").exists()


def test_every_export_masks_nested_values():
    result = run("draft.invalid", ("packet.pdf",))
    result.results[3].data["files"][0]["fields"]["xmp_author"] = {"private": ["SECRET-NESTED"]}
    before, after = snapshot(result), snapshot(result, True)
    diff = compare.compare(before, after)
    for body in (*render(result, True).values(), comparison_html(diff), json.dumps(diff)):
        assert "SECRET-NESTED" not in body and "Training Press" not in body
        for public in ("packet.pdf", "XMP author", fixtures.DIGESTS["packet.pdf"]):
            assert public in body


def test_html_contract_and_escaping():
    evil = '</td><script>alert("fixture")</script><img src=x onerror=demo>'
    result = run("draft.invalid", fixtures.VALID)
    result.results[0].observations.append(evil)
    change = compare.compare(snapshot(result), snapshot(run("reviewed.invalid")))
    for page in [render(result)["dossier.html"], comparison_html(change)]:
        assert "&lt;script&gt;" in page and evil not in page
        assert "<svg" in page and "Pipeline:" in page
        assert not re.search(r"https?://|<iframe|<img|<link\b|<script\s+src", page, re.I)
        scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
        assert len(scripts) == 1
        digest = b64encode(sha256(scripts[0].encode()).digest()).decode()
        assert f"'sha256-{digest}'" in page
        assert '<div class="tools" hidden>' in page
        assert "<tbody><tr " in page and "<tr hidden" not in page


def test_foreign_schema_and_redirected_list(local, capsys):
    local.mkdir()
    target = local.parent / "empty"
    target.mkdir()
    link_directory(local / "refused", target)
    assert cli.main(["--list"]) == 2
    assert "Redirected folder refused" in capsys.readouterr().err
    data = snapshot(run(names=("note.pdf",)))
    data["schema"] = "unrecognized"
    with pytest.raises(ValueError):
        compare.normalize(data)
