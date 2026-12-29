def tables(data):
    modules = data["results"]
    yield "Collection summary", ("Source", "Status", "Coverage"), [
        (r["name"], r["status"], r["detail"]) for r in modules
    ]
    footprint, files, observations = [], [], []
    for r in modules:
        if r["status"] in ("ERROR", "PARTIAL"):
            observations.append((r["name"], "Incomplete coverage. Do not infer absence."))
        for label, value in r["data"].items():
            if label == "files":
                for row in value:
                    details = "; ".join(f"{k}: {v}" for k, v in row.get("fields", {}).items())
                    details = f"XMP: {row['xmp']}; " + (details or ("Not read" if row.get("error") else "No selected tags"))
                    files.append((row["file"], row["status"],
                                  ", ".join(row.get("flags", [])) or row.get("error", "None flagged"),
                                  details))
            elif isinstance(value, dict):
                footprint.extend(("Record", k, v or "Absent") for k, v in value.items())
            elif label != "entries":
                footprint.append((r["name"], label,
                                  ", ".join(value) if isinstance(value, list) else str(value)))
        observations.extend((r["name"], note) for note in r["observations"])
    if footprint:
        yield "Fictional infrastructure", ("Source", "Field", "Value"), footprint
    if files:
        yield "File metadata", ("Fixture", "Status", "Review", "Selected tags"), files
        yield "Fixture integrity", ("Fixture", "Expected SHA-256"), [
            (r["file"], r["expected_sha256"]) for r in modules[3]["data"]["files"]
        ]
    if observations:
        yield "Review before release", ("Source", "Observation"), observations


def stamp(data):
    mode = "Values withheld" if data["redacted"] else "Fixture values shown"
    return f"{data['scope']} | {data['started_utc']} | {mode}"


LIMIT = "Status measures coverage, not safety. All names, records and coordinates are artificial."
