"""Local-only command line. All selectors are identifiers, not filesystem inputs."""
import argparse
import json
from datetime import datetime, timezone
import re
import sys

from .collectors.scenarios import CASES
from .exporters import render
from .exporters.html_exporter import comparison_html
from .compare import compare, read_report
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
    group.add_argument("--dir", choices=[FOLDER], help="Five healthy fixtures")
    cli.add_argument("--include-broken", action="store_true", help="Add the malformed PDF to --dir")
    cli.add_argument("--simulate-timeout", action="store_true", help="Fail the certificate card")
    cli.add_argument("--redact", action="store_true", help="Withhold metadata values in all exports")
    cli.add_argument("--output-dir", type=label, help="New folder name inside reports/")
    cli.add_argument("--diff", nargs=2, type=label, metavar=("BEFORE", "AFTER"),
                     help="Compare two reports/ folder labels")
    cli.add_argument("--list", action="store_true", help="List local snapshots")
    opts = cli.parse_args(args)
    if opts.diff or opts.list:
        if (opts.list and (opts.diff or opts.output_dir)) or any((
                opts.domain, opts.file, opts.dir, opts.simulate_timeout, opts.include_broken, opts.redact)):
            cli.error("Use --list alone or --diff BEFORE AFTER [--output-dir LABEL]")
        try:
            if opts.list:
                root = ROOT / "reports"
                if root.exists() and not redirected(root):
                    for folder in sorted(root.iterdir()):
                        try:
                            info = read_report(folder.name)
                        except (ValueError, KeyError, TypeError, IndexError, AttributeError,
                                OSError, argparse.ArgumentTypeError):
                            continue
                        print(folder.name, info["started_utc"], info["subject"], info["status"])
                return 0
            result = compare(*(read_report(n) for n in opts.diff))
            name = opts.output_dir or datetime.now(timezone.utc).strftime("diff-%Y%m%d-%H%M%S-%f")
            save({"diff.html": comparison_html(result),
                  "diff.json": json.dumps(result, indent=2) + "\n"}, name)
            print(f"{len(result['changes'])} differences | reports/{name}/diff.html")
            return 0
        except (ValueError, KeyError, TypeError, AttributeError, IndexError, RecursionError, OSError):
            print("Check both local snapshots and choose a new output label.", file=sys.stderr)
            return 2
    if not any((opts.domain, opts.file, opts.dir)):
        cli.error("Choose at least one exercise or fixture")
    if opts.simulate_timeout and not opts.domain:
        cli.error("--simulate-timeout requires --domain")
    if opts.include_broken and not opts.dir:
        cli.error("--include-broken requires --dir")
    names = (opts.file.split("/")[-1],) if opts.file else ()
    if opts.dir:
        names = tuple(DIGESTS) if opts.include_broken else VALID
    try:
        dossier = run(opts.domain, names, opts.simulate_timeout)
    except (ValueError, OSError):
        cli.error("Check policy.json")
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
