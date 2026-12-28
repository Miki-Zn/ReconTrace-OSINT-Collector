from io import BytesIO
from math import isfinite

from ..fixtures import DIGESTS, sample
from ..policy import load, sensitive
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
        if 34853 in exif:
            gps = exif.get_ifd(34853)
            fields["latitude"] = degrees(gps[2], gps[1], True)
            fields["longitude"] = degrees(gps[4], gps[3], False)
        return fields, flags, "NOT_CHECKED"


def _pdf(stream):
    from pypdf import PdfReader

    reader = PdfReader(stream, strict=True)
    meta = reader.metadata
    fields = {k: str(meta["/" + k]) for k in ("Author", "Creator", "Producer")
              if meta and "/" + k in meta}
    flags = []
    if "Author" in fields:
        if "\\Users\\" in fields["Author"]:
            flags.append("local path")
    if meta:
        created, modified = meta.creation_date, meta.modification_date
        if created:
            fields["created"] = created.isoformat()
        if modified:
            fields["modified"] = modified.isoformat()
        if created and modified and modified < created:
            flags.append("date order")
    try:
        packet = reader.xmp_metadata
        if packet is None:
            return fields, flags, "ABSENT"
        extra = {}
        if packet.dc_creator:
            extra["xmp_author"] = "; ".join(packet.dc_creator)
        if packet.pdf_producer:
            extra["xmp_producer"] = packet.pdf_producer
        for key, dt in (("xmp_created", packet.xmp_create_date),
                        ("xmp_modified", packet.xmp_modify_date)):
            if dt is not None:
                # The bundled packet encodes both instants in UTC.
                extra[key] = dt.isoformat() + ("Z" if dt.tzinfo is None else "")
    except Exception:
        return fields, flags, "UNSUPPORTED"
    if not extra:
        return fields, flags, "UNSUPPORTED"
    fields.update(extra)
    return fields, flags, "CHECKED"


def metadata(names, policy=None):
    if policy is None:
        policy = load()
    rows = []
    notes = []
    for name in names:
        row = {"file": name, "expected_sha256": DIGESTS[name]}
        try:
            stream = BytesIO(sample(name))
            fields, flags, xmp = (_pdf if name.endswith(".pdf") else _image)(stream)
            flags = sensitive(fields, policy) + flags
            row.update(status=Status.SUCCESS, fields=fields, flags=flags, xmp=xmp)
            if xmp == "UNSUPPORTED":
                notes.append(f"{name}: XMP unsupported; PDF info retained.")
            if flags:
                notes.append(f"{name}: review {', '.join(flags)} before sharing.")
        except Exception as exc:
            row.update(status=Status.ERROR, xmp="NOT_CHECKED", error=type(exc).__name__)
            notes.append(f"{name}: unreadable or unverified; no clearance.")
        rows.append(row)
    ok = sum(r["status"] == Status.SUCCESS for r in rows)
    status = Status.ERROR if not ok else Status.SUCCESS if ok == len(rows) else Status.PARTIAL
    if any(row["xmp"] == "UNSUPPORTED" for row in rows):
        status = Status.PARTIAL
    return CollectorResult("Metadata", status, f"{ok}/{len(rows)} files read", {"files": rows}, notes)
