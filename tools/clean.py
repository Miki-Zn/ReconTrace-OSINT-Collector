"""Remove only known caches and generated review/diff folders, never named reports."""
from pathlib import Path
import re
import shutil
import stat

root = Path(__file__).resolve().parents[1]


def plain(path):
    info = path.lstat()
    return stat.S_ISDIR(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 1024


def clean():
    caches = [root / ".pytest_cache"]
    for folder in ("recontrace", "recontrace/collectors", "recontrace/exporters", "tests", "tools"):
        parent = root
        for part in Path(folder).parts:
            parent /= part
            if not plain(parent):
                break
        else:
            caches.append(parent / "__pycache__")
    for path in caches:
        if path.exists() and plain(path) and path.resolve().is_relative_to(root):
            shutil.rmtree(path)
    reports = root / "reports"
    if not reports.exists() or not plain(reports):
        return
    for folder in reports.iterdir():
        if not re.fullmatch(r"(review|diff)-[0-9]{8}-[0-9]{6}-[0-9]{6}", folder.name) or not plain(folder):
            continue
        expected = ({"diff.json", "diff.html"} if folder.name.startswith("diff-")
                    else {"dossier.json", "dossier.html", "dossier.md"})
        files = list(folder.iterdir())
        if {f.name for f in files} == expected and all(stat.S_ISREG(f.lstat().st_mode) for f in files):
            for file in files:
                file.unlink()
            folder.rmdir()


if __name__ == "__main__":
    clean()
