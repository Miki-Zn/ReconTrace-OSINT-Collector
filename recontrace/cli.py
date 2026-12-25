"""Local-only command line. All selectors are identifiers, not filesystem inputs."""
import argparse
from datetime import datetime, timezone
import re
import sys

from .collectors.scenarios import CASES
from .exporters import render
from .fixtures import DIGESTS, FOLDER, ROOT, VALID, redirected
from .models import Status
from .pipeline import run


def label(value):
    if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}", value)
            or re.fullmatch(r"(?i:con|prn|aux|nul|com\d|lpt\d)", value)):
        raise argparse.ArgumentTypeError("Use a new local report label (letters, digits, - or _)")
    return value


def save(documents, output):
    base = ROOT / "reports"
    base.mkdir(exist_ok=True)
    if redirected(base):
        raise ValueError("Redirected output")
    directory = base / label(output)
    directory.mkdir()
    for name, body in documents.items():
        with (directory / name).open("x", encoding="utf-8", newline="\n") as dest:
            dest.write(body)
    return directory.name


def main(args=None):
    cli = argparse.ArgumentParser(description="Synthetic offline evidence review", allow_abbrev=False)
    cli.add_argument("--domain", choices=CASES, help="Fictional lesson ID")
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--file", choices=[f"{FOLDER}/{name}" for name in DIGESTS])
    group.add_argument("--dir", choices=[FOLDER], help="Four healthy fixtures")
    cli.add_argument("--include-broken", action="store_true", help="Add the malformed PDF to --dir")
    cli.add_argument("--simulate-timeout", action="store_true", help="Fail the certificate card")
    cli.add_argument("--redact", action="store_true", help="Withhold metadata values in all exports")
    cli.add_argument("--output-dir", type=label, help="New folder name inside reports/")
    opts = cli.parse_args(args)
    if not any((opts.domain, opts.file, opts.dir)):
        cli.error("Choose at least one exercise or fixture")
    if opts.simulate_timeout and not opts.domain:
        cli.error("--simulate-timeout requires --domain")
    if opts.include_broken and not opts.dir:
        cli.error("--include-broken requires --dir")
    names = (opts.file.split("/")[-1],) if opts.file else ()
    if opts.dir:
        names = tuple(DIGESTS) if opts.include_broken else VALID
    dossier = run(opts.domain, names, opts.simulate_timeout)
    folder = opts.output_dir or datetime.now(timezone.utc).strftime("review-%Y%m%d-%H%M%S-%f")
    try:
        save(render(dossier, opts.redact), folder)
    except (OSError, ValueError):
        print("Cannot write report. Check local access and choose an unused label.", file=sys.stderr)
        return 2
    print(f"{dossier.status} | reports/{folder}/dossier.html")
    return 0 if dossier.status == Status.SUCCESS else 1


if __name__ == "__main__":
    sys.exit(main())
