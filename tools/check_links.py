"""Check the repository's relative Markdown links without requesting URLs."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
links = re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", (root / "README.md").read_text(encoding="utf-8"))
for link in links:
    if ":" in link or link.startswith(("/", "\\")) or ".." in Path(link).parts:
        raise SystemExit(f"Not a local link: {link}")
    path = (root / link).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise SystemExit(f"Missing: {link}")
    if path.suffix == ".png" and not path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        raise SystemExit(f"Not a PNG: {link}")
if not {"examples/dossier.png", "examples/comparison.png"}.issubset(links):
    raise SystemExit("Missing gallery")
print(f"{len(links)} local references OK")
