# ReconTrace-OSINT-Collector

Offline Python laboratory for evaluating evidence quality, collector isolation, snapshot diffs, and accidental metadata disclosure.

`v1.1.0` runs completely offline with zero network calls, zero API keys, and deterministic outputs (`JSON`, `Markdown`, and standalone `HTML`) generated from local fixtures.

## Visual Overview

- **Dossier** ([examples/draft/dossier.html](examples/draft/dossier.html)) — collector coverage, processing path, and date order.
  ![Dossier with two metadata sources](examples/dossier.png)
- **Comparison** ([examples/diff.html](examples/diff.html)) — missing coverage is not treated as deletion.
  ![Changes across two synthetic exercises](examples/comparison.png)

> To inspect the bundled examples with no setup, open `START_HERE.html` locally.

## Key Capabilities

- **Zero-network architecture:** No HTTP clients, live lookups, retries, rate limits, or external schema fetches.
- **Isolated collectors:** Mail (authored `.invalid` cards), Certificates (case/wildcard variants with optional simulated timeout), Registration (snapshot-relative age), Metadata (`Pillow` & `pypdf` in memory), and Reputation (always `SKIPPED`).
- **Snapshot diffing & schema validation:** Compare local runs chronologically with `--diff`, validate outputs against `recontrace/dossier.schema.json` (JSON Schema 2020-12), and mask sensitive values across all formats with `--redact`.
- **Standalone HTML UI:** Client-side filtering runs via a hash-authorized inline script (no server required); tables remain readable with scripts disabled.
- **Deterministic status & exit semantics:** `SUCCESS`, `PARTIAL`, and `ERROR` with per-row authority, plus CLI exit codes `0` (complete), `1` (incomplete, reports written), and `2` (usage or output error).

## Quick Start

### 1. Requirements & Install

Requires **Python 3.11+** with `Pillow`, `pypdf`, `jsonschema` (for `--list` and `--diff`), and `pytest` (for tests):

```bash
python3 -m pip install -r requirements.txt pytest
```

For air-gapped setups with a local wheel directory (wheels are not bundled):

```bash
python3 -m pip install --no-index --find-links ./wheelhouse -r requirements.txt
```

### 2. Run the CLI

Run from the repository root using forward slashes (including on Windows). Each `--output-dir` creates a new folder under `reports/` (or a UTC-based name if omitted) and never reuses existing folders.

```bash
# Single scenario / file / full fixture set
python3 -m recontrace --domain reviewed.invalid
python3 -m recontrace --file tests/fixtures/note.pdf
python3 -m recontrace --dir tests/fixtures
python3 -m recontrace --domain draft.invalid --file tests/fixtures/card.jpg

# Build two snapshots and compare them
python3 -m recontrace --domain draft.invalid --dir tests/fixtures --output-dir draft
python3 -m recontrace --domain reviewed.invalid --dir tests/fixtures --simulate-timeout --include-broken --redact --output-dir partial
python3 -m recontrace --list
python3 -m recontrace --diff draft partial --output-dir comparison
```

### 3. Run Tests

```bash
python3 -m pytest -q
```

**Important CLI notes:**
- Directory mode reads only the five known intact fixtures and ignores newly added files.
- `--include-broken` adds the intentional negative test failure (`broken.pdf`).
- `--redact` hides selected file tag values in all outputs without modifying source files (domain cards, fixture names, hashes, and flags remain visible).

## Architecture & Collectors

| Component | Evidence | Failure Handling |
| --- | --- | --- |
| **Mail** | Authored `A`, `AAAA`, `MX`, `NS`, `TXT`, and `DMARC` cards (non-sending) | Descriptive policy labels, not RFC validation |
| **Certificates** | Fictional labels with duplicates, case, and wildcard notation | Optional immediate simulated timeout; `ERROR` ≠ absent |
| **Registration** | Authored dates and registry fields | Age uses the stated snapshot date, not wall-clock time |
| **Metadata** | `Pillow` and `pypdf` read checked fixture bytes in memory | Per-file errors; intact files survive |
| **Reputation** | Not evaluated | Always `SKIPPED` |

A skipped source does not lower coverage. A mix of failed and successful work produces `PARTIAL`; if nothing requested succeeds, the result is `ERROR`.

## Snapshot Workflow & Review Policy

- **Listing & diffing:** `--list` shows local snapshot labels under `reports/`. Pass two labels (not paths) to `--diff` in chronological order and open `reports/comparison/diff.html` or `diff.json`.
- **Diff rules:** A newly selected file counts as one addition. Missing collectors, unsupported XMP, and file errors never imply removals. If either snapshot is redacted, tag values are hidden on both sides, and already-masked fields are not compared for equality. Identical runs at different times produce no changes.
- **Schema safety:** The comparison reader supports the current training schema and legacy `v1` snapshots (with unknown policy / unchecked XMP), while rejecting redirected paths and documents over 512 KiB.
- **Policy configuration:** Edit `recontrace/policy.json` before a run (`recent_days`: exclusive threshold `1`–`365`; `sensitive_tags`: labels listed in `policy.py`). Each dossier records its profile; disabling a label does not remove tags, weaken masking, or disable path/date-order checks.
- **PDF Info vs. XMP:** Both stay separate. XMP states are `CHECKED` (at least one supported field decoded), `ABSENT` (no XMP packet), `UNSUPPORTED` (no usable supported fields or decode error), and `NOT_CHECKED` (images, unreadable files, or legacy runs).
- **Date timelines:** `packet.pdf` contrasts two date sequences; each pair is ordered independently with no common scale or EXIF timezone.

## Sample Output

Excerpt from [examples/draft/dossier.md](examples/draft/dossier.md):

| Source | Field | Value |
| --- | --- | --- |
| Record | A | `192.0.2.10` |
| Mail | DMARC | `absent` |
| Certificates | labels | `preview.draft.invalid`, `www.draft.invalid` |

| Fixture | Status | Review | Selected tags |
| --- | --- | --- | --- |
| `card.jpg` | `SUCCESS` | device model, software version, location | `camera: ExampleCam-Z; software: MockStudio 8.0; modified: 2025:01:09 10:11:12; original: 2025:01:09 10:10:00; latitude: -0.01; longitude: -0.02` |
| `clean.png` | `SUCCESS` | None flagged | No selected tags |

Compare with [examples/partial/dossier.md](examples/partial/dossier.md): missing certificate evidence does not prove certificates are absent; reversed dates warrant checking edit history rather than assuming tampering; missing selected EXIF fields cannot prove all private data has been removed. Document bodies, attachments, image XMP, and hidden revisions are outside this lab's scope.

## Reproducibility

- Fixtures contain no personal documents or photographs; GPS values are synthetic test inputs.
- Source generator: `tools/make_fixtures.py` (generate a separate comparison set in an empty folder with `python3 tools/make_fixtures.py comparison`).
- Do not overwrite shipped fixtures: binary output may vary across library versions. `recontrace/fixtures.py` stores fixed SHA-256 digests as integrity checks (not cryptographic signatures).
- `tests/fixtures/broken.pdf` is intentionally truncated as a negative test case. Timestamps vary between runs.

## Scope & Disclaimer

This is a fictional training exercise for defensive reviews of material you own or are authorized to examine. It does not collect public data or accept arbitrary targets or documents. `.invalid` labels select lessons, not real destinations. No finding is an allegation, and `SUCCESS` measures processing rather than safety.