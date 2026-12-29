# Technical specification / 1.2

## Scope and input contract

This is an offline training exercise about defensive review. Do not treat
it as a registry lookup, real investigation, abuse classification or proof
of document tampering. It has no network collectors, keys, discovery mode,
server or arbitrary file import. The two .invalid identifiers choose authored
cards. Mail labels do not implement RFC validation. Certificate entries
are normalized and deduplicated; registration age uses the exercise date.
Reputation is always SKIPPED.

Run the installed recontrace command or python3 -m recontrace. At least
one selector is required unless listing or comparing.

| Option | Meaning |
| --- | --- |
| --domain draft.invalid or reviewed.invalid | Choose a fictional scenario |
| --file tests/fixtures/NAME | One exact fixture identifier with forward slashes |
| --dir tests/fixtures | The five intact samples, not a directory scan |
| --include-broken | Add broken.pdf to directory mode |
| --simulate-timeout | Fail the certificate card; requires a domain |
| --redact | Withhold tag values from the exported snapshot |
| --output-dir LABEL | A new folder in reports/ under the working directory |
| --auto-suffix | On collision choose LABEL-1, LABEL-2, etc.; requires an output label |
| --verbose | Print local policy path, runtime, dependencies and stages on stderr |
| --list | List valid snapshots; report malformed entries and missing snapshots |
| --diff BEFORE AFTER | Compare two snapshot labels, optionally naming the result |

Labels are 1-48 ASCII letters, digits, underscores or hyphens, beginning
with a letter or digit. Windows device names are forbidden. When necessary
the base label is shortened to fit a suffix. There is no overwrite switch.
Exit codes: 0 complete, 1 incomplete with reports, 2 misuse, bad input
or output failure. A partially invalid listing prints valid entries and
returns 2. A comparison folder is not a snapshot. Labels and inputs are
checked for redirection, not protected against concurrent filesystem changes.
Work in a trusted, local, writable directory.

## Evidence and limits

Six artificial fixtures are shipped. card.jpg contains invented coordinates;
proof.tiff contains device tags; clean.png has no selected tags. note.pdf
uses Info properties without XMP. packet.pdf adds document-level XMP.
broken.pdf is intentionally truncated. Fixture SHA-256 digests and a
64 KiB cap are checked before parsing. The generator in tools/make_fixtures.py
writes to a new directory only. Encoder versions can change the bytes.
Do not replace shipped fixtures. Expected digests identify the selected
files, not proof of authenticity or successful parsing.

Info and XMP fields remain distinct. PDF creator, author, producer and dates
are read from Info. Selected XMP creator, producer and timestamps are read
from the document packet. CHECKED means at least one selected XMP value was
decoded, ABSENT means no packet, UNSUPPORTED marks an unreadable or unsupported
packet, NOT_CHECKED means no XMP examination (images, unreadable files or
legacy data). Image XMP, file content, attachments and prior revisions are
outside coverage. Timeline rows order pairs independently, not on a shared
scale. The fixture PDF times are UTC; EXIF offsets are unknown.

## Contracts

Each collector returns SUCCESS, PARTIAL, ERROR or SKIPPED. Errors in one
source do not clear evidence from others. A mixture of success and failure
is PARTIAL; an all-failure run is ERROR. Counts indicate coverage, not risk.

A single snapshot supplies dossier.json, dossier.md and dossier.html.
The local dossier.schema.json uses JSON Schema 2020-12. Its identifier is
not fetched. Provenance includes schema_version, package_version,
python_version, UTC start and the SHA-256 of the exact policy.json bytes read.
No absolute runtime paths are serialized. The path in the PDF author field
is fictional. For reproducible comparisons, the example tests pin the
saved time and Python version only. The package version and policy hash
must match the release.

policy.json records the exclusive recent_days threshold (1-365) and
sensitive_tags selected from policy.py. Inspect its actual location with
--verbose. This is review policy, not a masking allowlist. Redaction replaces
each file tag value, including any nested content, as a unit. Names,
expected hashes, review flags, policy, card data and coverage remain visible.
Original samples are never modified. The comparison reader accepts v1 and
v1.1 dossiers without inventing their provenance. Input limit: 512 KiB per
dossier. Comparison writes diff.json and diff.html. Masking on either side
hides file values on both sides. A failed source is not a deletion.
Differences refer to report contents; identical tags may be unknowable
behind masking. Inventory rows are included in filter counts but are not
changes. Filters use a hash-authorized inline script; without it all
tables remain visible. HTML needs no remote resources.

## Build and verification

Prepare local wheels for setuptools >=77, dependencies in pyproject.toml,
the dev extra and their transitive dependencies. Use make install with
WHEELHOUSE and PYTHON overrides if needed. make test runs pytest; make smoke
checks the installed command from a temporary directory and the local README
links. make clean removes known Python caches and only timestamp-named
review/diff directories with the exact generated file set. Named reports
should not imitate those reserved timestamp patterns.

The workflow for main uses hosted Linux Python 3.11/3.12. Hosted CI must
provision the checkout, Python and packages before checks; this is separate
from the lab's offline execution. No CI result is asserted by this document.
