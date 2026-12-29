# ReconTrace / reviewed.invalid / PARTIAL

SYNTHETIC / OFFLINE | 2026-12-29T12:35:31+00:00 | Values withheld

Status measures coverage, not safety. All names, records and coordinates are artificial.

## Collection summary

| Source | Status | Coverage |
| --- | --- | --- |
| Mail | SUCCESS | Fictional non-sending domain |
| Certificates | ERROR | Simulated timeout; coverage unknown |
| Registration | SUCCESS | Snapshot clock, not run time |
| Metadata | PARTIAL | 5/6 files read |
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
| card.jpg | SUCCESS | device model, software version, location | XMP: NOT_CHECKED; camera: [withheld]; software: [withheld]; modified: [withheld]; original: [withheld]; latitude: [withheld]; longitude: [withheld] |
| clean.png | SUCCESS | None flagged | XMP: NOT_CHECKED; No selected tags |
| note.pdf | SUCCESS | author, software version, producer, local path, date order | XMP: ABSENT; Author: [withheld]; Creator: [withheld]; Producer: [withheld]; created: [withheld]; modified: [withheld] |
| packet.pdf | SUCCESS | author, software version, producer, XMP author, XMP producer, local path, date order | XMP: CHECKED; Author: [withheld]; Creator: [withheld]; Producer: [withheld]; created: [withheld]; modified: [withheld]; xmp_author: [withheld]; xmp_producer: [withheld]; xmp_created: [withheld]; xmp_modified: [withheld] |
| proof.tiff | SUCCESS | device model, software version | XMP: NOT_CHECKED; camera: [withheld]; software: [withheld]; modified: [withheld]; original: [withheld] |
| broken.pdf | ERROR | PdfReadError | XMP: NOT_CHECKED; Not read |

## Fixture integrity

| Fixture | Expected SHA-256 |
| --- | --- |
| card.jpg | b6d54ead06a91b7d682257d9a6e00e944ce867bebbbcacda4dc5c5d3823e55c7 |
| clean.png | f8b30d5f750724441876f97b1763d1951c0270738013d24e5fe2d2c8ccdb55c5 |
| note.pdf | 9c5752c9def5f2822ce05c802161c7d8cf1ba89a69278dbb20bc3bbb220eb386 |
| packet.pdf | 7979503b35c05b1744a9c9db8dfa165e438227c31eab27bee30258cc917029ac |
| proof.tiff | 664652063339be800b2278cd63c8f383f706136a3bf9397ac098302c9e485a5c |
| broken.pdf | 49d614015d971108065b6ec16adee348ad8cdff19da14bcc9d9332dafbc946eb |

## Review before release

| Source | Observation |
| --- | --- |
| Certificates | Incomplete coverage. Do not infer absence. |
| Metadata | Incomplete coverage. Do not infer absence. |
| Metadata | card.jpg: review device model, software version, location before sharing. |
| Metadata | note.pdf: review author, software version, producer, local path, date order before sharing. |
| Metadata | packet.pdf: review author, software version, producer, XMP author, XMP producer, local path, date order before sharing. |
| Metadata | proof.tiff: review device model, software version before sharing. |
| Metadata | broken.pdf: unreadable or unverified; no clearance. |
