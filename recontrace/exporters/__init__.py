"""All formats share a single data snapshot."""
from dataclasses import asdict
import json

from .markdown_exporter import markdown
from .html_exporter import html_report


def snapshot(dossier, redact=False):
    data = asdict(dossier)
    data["redacted"] = redact
    if redact:
        for result in data["results"]:
            for row in result["data"].get("files", []):
                if "fields" in row:
                    row["fields"] = dict.fromkeys(row["fields"], "[withheld]")
    return data


def render(dossier, redact=False):
    data = snapshot(dossier, redact)
    return {
        "dossier.json": json.dumps(data, indent=2, allow_nan=False) + "\n",
        "dossier.md": markdown(data),
        "dossier.html": html_report(data),
    }
