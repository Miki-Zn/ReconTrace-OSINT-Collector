# ReconTrace / draft.invalid / SUCCESS

SYNTHETIC / OFFLINE | 2026-12-27T21:05:04+00:00 | Fixture values shown

Status measures coverage, not safety. All names, records and coordinates are artificial.

## Collection summary

| Source | Status | Coverage |
| --- | --- | --- |
| Mail | SUCCESS | Fictional non-sending domain |
| Certificates | SUCCESS | Labels only; not active hosts |
| Registration | SUCCESS | Snapshot clock, not run time |
| Metadata | SUCCESS | 5/5 files read |
| Reputation | SKIPPED | Not evaluated in this edition |

## Fictional infrastructure

| Source | Field | Value |
| --- | --- | --- |
| Record | A | 192.0.2.10 |
| Record | AAAA | 2001:db8::10 |
| Record | MX | 10 mail.draft.invalid |
| Record | NS | ns.draft.invalid |
| Record | TXT | v=spf1 -all |
| Record | DMARC | Absent |
| Mail | SPF | present / deny all |
| Mail | DMARC | absent |
| Certificates | labels | preview.draft.invalid, www.draft.invalid |
| Registration | registrar | Mock Registry |
| Registration | created | 2025-01-10 |
| Registration | expires | 2027-01-10 |
| Registration | status | ok |
| Registration | as_of | 2025-01-15 |
| Registration | age_days | 5 |

## File metadata

| Fixture | Status | Review | Selected tags |
| --- | --- | --- | --- |
| card.jpg | SUCCESS | device model, software version, location | XMP: NOT_CHECKED; camera: ExampleCam-Z; software: MockStudio 8.0; modified: 2025:01:09 10:11:12; original: 2025:01:09 10:10:00; latitude: -0.01; longitude: -0.02 |
| clean.png | SUCCESS | None flagged | XMP: NOT_CHECKED; No selected tags |
| note.pdf | SUCCESS | author, software version, producer, local path, date order | XMP: ABSENT; Author: C:\\Users\\Fixture-07\\Drafts; Creator: Imaginary Editor 4.2; Producer: Fixture Lab 1.0; created: 2025-01-10T12:00:00+00:00; modified: 2025-01-08T16:00:00+00:00 |
| packet.pdf | SUCCESS | author, software version, producer, XMP author, XMP producer, local path, date order | XMP: CHECKED; Author: C:\\Users\\Fixture-07\\Drafts; Creator: Imaginary Editor 4.2; Producer: Fixture Lab 1.0; created: 2025-01-10T12:00:00+00:00; modified: 2025-01-08T16:00:00+00:00; xmp_author: Fixture Studio; xmp_producer: Training Press 2.0; xmp_created: 2025-01-10T12:00:00Z; xmp_modified: 2025-01-11T10:00:00Z |
| proof.tiff | SUCCESS | device model, software version | XMP: NOT_CHECKED; camera: ExampleCam-Z; software: MockStudio 8.0; modified: 2025:01:09 10:11:12; original: 2025:01:09 10:10:00 |

## Review before release

| Source | Observation |
| --- | --- |
| Mail | No DMARC policy in the exercise. Review mail settings before release. |
| Certificates | Check whether the preview label belongs in the release inventory. |
| Registration | Recent registration in this exercise is not evidence of abuse. |
| Metadata | card.jpg: review device model, software version, location before sharing. |
| Metadata | note.pdf: review author, software version, producer, local path, date order before sharing. |
| Metadata | packet.pdf: review author, software version, producer, XMP author, XMP producer, local path, date order before sharing. |
| Metadata | proof.tiff: review device model, software version before sharing. |
