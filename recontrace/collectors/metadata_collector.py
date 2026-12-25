from io import BytesIO
from math import isfinite

from ..fixtures import DIGESTS, sample
from ..models import CollectorResult, Status


def degrees(values, hemisphere, latitude):
    d, m, s = map(float, values)
    limit = 90 if latitude else 180
    if not all(map(isfinite, (d, m, s))) or not (0 <= d <= limit and 0 <= m < 60 and 0 <= s < 60):
        raise ValueError("Invalid components")
    if hemisphere not in (("N", "S") if latitude else ("E", "W")):
        raise ValueError("Invalid hemisphere")
    decimal = d + m / 60 + s / 3600
    if decimal > limit:
        raise ValueError("Out of range")
    return round(-decimal if hemisphere in ("S", "W") else decimal, 7)


def _image(stream):
    from PIL import Image

    with Image.open(stream) as image:
        image.load()
        exif = image.getexif()
        fields = {label: str(exif[key]) for key, label in [
            (272, "camera"), (305, "software"), (306, "modified"), (36867, "original")
        ] if key in exif}
        flags = []
        if "camera" in fields:
            flags.append("device model")
        if "software" in fields:
            flags.append("software version")
        if 34853 in exif:
            gps = exif.get_ifd(34853)
            fields["latitude"] = degrees(gps[2], gps[1], True)
            fields["longitude"] = degrees(gps[4], gps[3], False)
            flags.append("location")
        return fields, flags


def _pdf(stream):
    from pypdf import PdfReader

    meta = PdfReader(stream, strict=True).metadata
    fields = {k: str(meta["/" + k]) for k in ("Author", "Creator", "Producer")
              if meta and "/" + k in meta}
    flags = []
    if "Author" in fields:
        flags.append("author")
        if "\\Users\\" in fields["Author"]:
            flags.append("local path")
    if "Creator" in fields:
        flags.append("software version")
    if meta:
        created, modified = meta.creation_date, meta.modification_date
        if created:
            fields["created"] = created.isoformat()
        if modified:
            fields["modified"] = modified.isoformat()
        if created and modified and modified < created:
            flags.append("date order")
    return fields, flags


def metadata(names):
    rows = []
    notes = []
    for name in names:
        row = {"file": name, "expected_sha256": DIGESTS[name]}
        try:
            stream = BytesIO(sample(name))
            fields, flags = (_pdf if name.endswith(".pdf") else _image)(stream)
            row.update(status=Status.SUCCESS, fields=fields, flags=flags)
            if flags:
                notes.append(f"{name}: review {', '.join(flags)} before sharing.")
        except Exception as exc:
            row.update(status=Status.ERROR, error=type(exc).__name__)
            notes.append(f"{name}: unreadable or unverified; no clearance.")
        rows.append(row)
    ok = sum(r["status"] == Status.SUCCESS for r in rows)
    status = Status.ERROR if not ok else Status.SUCCESS if ok == len(rows) else Status.PARTIAL
    return CollectorResult("Metadata", status, f"{ok}/{len(rows)} files read", {"files": rows}, notes)
