"""Compare two local, synthetic snapshots without re-running collectors."""
from copy import deepcopy
import json
from pathlib import Path

from .fixtures import redirected
from .masking import WITHHELD

ROOT = Path(".")

LIMIT = 512 * 1024
MISSING = object()


def validate(data, *, previous=False):
    from jsonschema import Draft202012Validator, FormatChecker
    schema = json.loads(Path(__file__).with_name("dossier.schema.json").read_text(encoding="utf-8"))
    if previous:
        for field in ("policy_sha256", "schema_version", "package_version", "python_version"):
            del schema["properties"][field]
            schema["required"].remove(field)
        schema["properties"]["schema"]["enum"] = ["recontrace.training.v1.1"]
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    if not validator.is_valid(data):
        raise ValueError("Invalid training dossier")
    files = data["results"][3]["data"].get("files", [])
    if len({r["file"] for r in files}) != len(files):
        raise ValueError("Duplicate fixture")


def normalize(data):
    if not isinstance(data, dict):
        raise ValueError("Expected object")
    legacy = data.get("schema") == "recontrace.training.v1"
    if legacy:
        data = deepcopy(data)
        data["schema"] = "recontrace.training.v1.1"
        data["policy"] = {"recent_days": 30, "sensitive_tags": []}
        for row in data["results"][3]["data"].get("files", []):
            row["xmp"] = "NOT_CHECKED"
    validate(data, previous=data.get("schema") == "recontrace.training.v1.1")
    if legacy:
        data["policy"] = None  # No profile was recorded.
    return data


def read_report(name):
    from .cli import label
    root = ROOT / "reports"
    folder = root / label(name)
    path = folder / "dossier.json"
    for part in (root, folder, path):
        try:
            if redirected(part):
                raise ValueError(f"Redirected path refused for snapshot '{name}'")
        except (FileNotFoundError, NotADirectoryError):
            if part == root:
                raise ValueError("Missing reports/ directory") from None
            raise ValueError(f"Snapshot '{name}' not found") from None
    if not path.is_file():
        raise ValueError(f"Snapshot '{name}' is not a regular file")
    with path.open("rb") as src:
        body = src.read(LIMIT + 1)
    if len(body) > LIMIT:
        raise ValueError(f"Snapshot '{name}' exceeds 512 KiB")
    try:
        return normalize(json.loads(body.decode("utf-8")))
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, RecursionError):
        raise ValueError(f"Snapshot '{name}' failed JSON/schema validation") from None


def flatten(value, prefix=""):
    if isinstance(value, dict):
        return {key: v for k, item in value.items()
                for key, v in flatten(item, f"{prefix}.{k}" if prefix else k).items()}
    return {prefix: value}


def compare(left, right):
    rows = []
    private = left["redacted"] or right["redacted"]

    def show(v):
        if v is MISSING:
            return "-"
        return v if isinstance(v, str) else json.dumps(v, ensure_ascii=True)

    def add(kind, path, a, b):
        rows.append([kind, path, show(a), show(b)])

    def differences(path, a, b, values=False):
        for key in sorted(a.keys() | b.keys()):
            old, new = a.get(key, MISSING), b.get(key, MISSING)
            if old == new:
                continue
            if old is MISSING:
                kind = "Added"
            elif new is MISSING:
                kind = "Removed"
            elif values and private:
                kind = "Masked"
            elif key == "status":
                kind = "Status"
            else:
                kind = "Changed"
            if values and private:
                old, new = [WITHHELD if v is not MISSING else v for v in (old, new)]
            add(kind, f"{path} / {key}", old, new)

    if left["redacted"] != right["redacted"]:
        add("Masked", "Report / redaction", *["On" if d["redacted"] else "Off" for d in (left, right)])
    differences("Report", *[{k: d[k] for k in ("subject", "status", "policy")} for d in (left, right)])
    for a, b in zip(left["results"], right["results"], strict=True):
        name = a["name"]
        if a["status"] != b["status"]:
            add("Status", name, a["status"], b["status"])
        if any(s["status"] in ("ERROR", "SKIPPED") for s in (a, b)):
            if a["status"] != b["status"]:
                add("Unknown", name + " / coverage", a["detail"], b["detail"])
            continue
        if name != "Metadata":
            differences(name, flatten(a["data"]), flatten(b["data"]))
            differences(name, {"notes": a["observations"]}, {"notes": b["observations"]})
            continue
        first, second = [{f["file"]: f for f in r["data"]["files"]} for r in (a, b)]
        for filename in sorted(first.keys() | second.keys()):
            x, y = first.get(filename), second.get(filename)
            if not x or not y:
                add("Added" if y else "Removed", filename,
                    x["status"] if x else MISSING, y["status"] if y else MISSING)
                continue
            differences(filename, *[{k: r[k] for k in ("status", "xmp", "expected_sha256", "error", "flags")
                                     if k in r} for r in (x, y)])
            if "ERROR" in (x["status"], y["status"]):
                continue
            fields = [r["fields"].copy() for r in (x, y)]
            if any(r["xmp"] in {"NOT_CHECKED", "UNSUPPORTED"} for r in (x, y)):
                fields = [{k: v for k, v in f.items() if not k.startswith("xmp_")} for f in fields]
            differences(filename, *fields, values=True)

    def summary(d):
        return {**{k: d[k] for k in ("subject", "started_utc", "status", "redacted")},
                "fixtures": [{k: row[k] for k in ("file", "expected_sha256", "flags") if k in row}
                             for row in d["results"][3]["data"].get("files", [])]}

    return {"scope": "SYNTHETIC / OFFLINE", "mask_values": private,
            "runs": [summary(left), summary(right)],
            "changes": rows}
