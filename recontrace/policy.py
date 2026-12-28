"""Small, closed vocabulary. A policy never changes collection or masking."""
import json
from pathlib import Path

TAGS = {
    "Author": "author", "Creator": "software version", "Producer": "producer",
    "camera": "device model", "software": "software version",
    "latitude": "location", "longitude": "location",
    "xmp_author": "XMP author", "xmp_producer": "XMP producer",
}


def validate(config):
    if not isinstance(config, dict) or set(config) != {"recent_days", "sensitive_tags"}:
        raise ValueError("Invalid policy keys")
    limit, tags = config["recent_days"], config["sensitive_tags"]
    if type(limit) is not int or not 1 <= limit <= 365:
        raise ValueError("Invalid age threshold")
    if (not isinstance(tags, list) or not all(isinstance(t, str) and t in TAGS for t in tags)
            or len(tags) != len(set(tags))):
        raise ValueError("Invalid sensitive tag list")
    return config


def load():
    return validate(json.loads(Path(__file__).with_name("policy.json").read_text(encoding="utf-8")))


def sensitive(fields, policy):
    return list(dict.fromkeys(TAGS[k] for k in policy["sensitive_tags"] if k in fields))
