# ReconTrace-OSINT-Collector

An offline Python laboratory for evaluating evidence quality, collector isolation, and accidental metadata disclosure.

`ReconTrace-OSINT-Collector` is a deterministic training edition (`v1.0.0`) designed for defensive reviews of owned or authorized materials. It performs no network calls, accepts no live targets, and generates JSON, Markdown, and standalone HTML dossiers from local fixtures.

## Highlights

- **Zero-network architecture:** No HTTP clients, live lookups, retries, rate limits, or API keys.
- **Isolated collectors:** Mail (authored `.invalid` cards), Certificates (fictional labels, case/wildcard variants, optional simulated timeout), Registration (snapshot-relative age), Metadata (`Pillow` and `pypdf` in-memory parsing), and Reputation (always `SKIPPED`).
- **Explicit outcome semantics:** `SUCCESS`, `PARTIAL`, and `ERROR` statuses with per-row authority, plus `--redact` for withholding selected file tag values in outputs without mutating source files.
- **Reproducible fixtures:** Fixed SHA-256 integrity checks in `recontrace/fixtures.py` and deterministic CLI exit codes (`0` complete, `1` incomplete with reports written, `2` usage/output error).

## Quick Start

### 1. View bundled examples (no setup required)

Open `START_HERE.html` after extracting the project, or inspect the prebuilt dossiers under `examples/draft/` and `examples/partial/`.

### 2. Install dependencies

Requires **Python 3.11+** with `Pillow`, `pypdf`, and `pytest`:

```bash
python3 -m pip install -r requirements.txt pytest
```

If you work in an air-gapped environment with a local wheel directory:

```bash
python3 -m pip install --no-index --find-links ./wheelhouse -r requirements.txt
```

### 3. Run the CLI

Run commands from the repository root (use forward slashes in paths):

```bash
python3 -m recontrace --domain reviewed.invalid
python3 -m recontrace --file tests/fixtures/note.pdf
python3 -m recontrace --dir tests/fixtures
python3 -m recontrace --domain draft.invalid --file tests/fixtures/card.jpg
python3 -m recontrace --domain draft.invalid --dir tests/fixtures --output-dir draft
python3 -m recontrace --domain reviewed.invalid --dir tests/fixtures --simulate-timeout --include-broken --redact --output-dir partial
```

Each run writes to a new subfolder under `reports/` (using a UTC timestamp if `--output-dir` is omitted) and never reuses existing folders.

### 4. Run tests

```bash
python3 -m pytest -q
```

## How Evidence Is Modeled

| Collector | Input | Failure & Edge-Case Behavior |
| --- | --- | --- |
| Mail | Authored `A`, `AAAA`, `MX`, `NS`, `TXT`, and `DMARC` cards | Descriptive policy labels; not RFC validation |
| Certificates | Fictional labels (duplicates, casing, wildcards) | Optional immediate simulated timeout; `ERROR` != absent |
| Registration | Authored dates and registry fields | Age computed against snapshot date, not wall clock |
| Metadata | Checked fixture bytes read in memory | Per-file errors; intact files still report |
| Reputation | Not evaluated | Always `SKIPPED` |

Directory mode reads only the four known intact fixtures—it does not enumerate arbitrary files added to the folder.

## Sample Output

Excerpt from `examples/draft/dossier.md`:

- **DNS / Mail / Certs:** `A` -> `192.0.2.10`, `DMARC` -> `absent`, certs -> `preview.draft.invalid`, `www.draft.invalid`.
- **Media metadata:** `card.jpg` (`SUCCESS`: camera/software tags, timestamps, test GPS coordinates `-0.01`, `-0.02`); `clean.png` (`SUCCESS`: no flagged tags).

Interpretation notes:
- Compare against `examples/partial/dossier.md` to see how missing collector evidence differs from confirmed absence.
- Reversed EXIF dates warrant checking edit history, not assuming tampering.
- Absence of selected EXIF fields does not prove all private data is gone; document bodies, attachments, XMP, and hidden revisions are out of scope.

## Reproducibility & Fixtures

- Fixture generation lives in `tools/make_fixtures.py` (for a separate comparison set in an empty folder: `python3 tools/make_fixtures.py comparison`).
- Keep shipped fixtures intact: SHA-256 digests in `recontrace/fixtures.py` verify integrity, not cryptographic signatures.
- `tests/fixtures/broken.pdf` is intentionally truncated as a negative test case.

## Scope & Disclaimer

For educational and defensive review only. `.invalid` domains select training scenarios rather than real destinations, and no finding constitutes an allegation or safety guarantee.