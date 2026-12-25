# ReconTrace / reviewed.invalid / PARTIAL

SYNTHETIC / OFFLINE | 2026-12-23T12:31:46+00:00 | Values withheld

Status measures coverage, not safety. All names, records and coordinates are artificial.

## Collection summary

| Source | Status | Coverage |
| --- | --- | --- |
| Mail | SUCCESS | Fictional non-sending domain |
| Certificates | ERROR | Simulated timeout; coverage unknown |
| Registration | SUCCESS | Snapshot clock, not run time |
| Metadata | PARTIAL | 4/5 files read |
| Reputation | SKIPPED | Not evaluated in this edition |

## Fictional infrastructure

| Source | Field | Value |
| --- | --- | --- |
| Record | A | 192.0.2.10 |
| Record | AAAA | 2001:db8::10 |
| Record | MX | 10 mail.reviewed.invalid |
| Record | NS | ns.reviewed.invalid |
| Record | TXT | v=spf1 -all |
| Record | DMARC | v=DMARC1; p=reject |
| Mail | SPF | present / deny all |
| Mail | DMARC | present / reject |
| Registration | registrar | Mock Registry |
| Registration | created | 2023-05-02 |
| Registration | expires | 2027-01-10 |
| Registration | status | ok |
| Registration | as_of | 2025-01-15 |
| Registration | age_days | 624 |

## File metadata

| Fixture | Status | Review | Selected tags |
| --- | --- | --- | --- |
| card.jpg | SUCCESS | device model, software version, location | camera: [withheld]; software: [withheld]; modified: [withheld]; original: [withheld]; latitude: [withheld]; longitude: [withheld] |
| clean.png | SUCCESS | None flagged | No selected tags |
| note.pdf | SUCCESS | author, local path, software version, date order | Author: [withheld]; Creator: [withheld]; Producer: [withheld]; created: [withheld]; modified: [withheld] |
| proof.tiff | SUCCESS | device model, software version | camera: [withheld]; software: [withheld]; modified: [withheld]; original: [withheld] |
| broken.pdf | ERROR | PdfReadError | Not read |

## Review before release

| Source | Observation |
| --- | --- |
| Certificates | Incomplete coverage. Do not infer absence. |
| Metadata | Incomplete coverage. Do not infer absence. |
| Metadata | card.jpg: review device model, software version, location before sharing. |
| Metadata | note.pdf: review author, local path, software version, date order before sharing. |
| Metadata | proof.tiff: review device model, software version before sharing. |
| Metadata | broken.pdf: unreadable or unverified; no clearance. |
