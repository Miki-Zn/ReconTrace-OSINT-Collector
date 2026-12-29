"""Suppress each tag value as a unit, including nested values."""
WITHHELD = "[withheld]"


def mask_files(data):
    for result in data["results"]:
        for row in result["data"].get("files", []):
            if "fields" in row:
                row["fields"] = dict.fromkeys(row["fields"], WITHHELD)
