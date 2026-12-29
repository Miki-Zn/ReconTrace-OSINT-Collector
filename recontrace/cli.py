"""Local-only command line. All selectors are identifiers, not filesystem inputs."""
import argparse
import json
from datetime import datetime, timezone
import re
import sys
from pathlib import Path
from importlib.metadata import version

from . import __version__, policy
from .collectors.scenarios import CASES
from .exporters import render
from .exporters.html_exporter import comparison_html
from .compare import compare, read_report
from .fixtures import DIGESTS, FOLDER, VALID, redirected
from .models import Status
from .pipeline import run


ROOT = Path(".")


def label(value):
    if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}", value)
            or re.fullmatch(r"(?i:con|prn|aux|nul|com\d|lpt\d)", value)):
        raise argparse.ArgumentTypeError("Use a new local report label (letters, digits, - or _)")
    return value


def save(documents, output, auto_suffix=False):
    base = ROOT / "reports"
    try:
        base.mkdir()
    except FileExistsError:
        if redirected(base) or not base.is_dir():
            raise ValueError("Unsafe reports/ directory")
    for number in range(1000):
        suffix = f"-{number}" if number else ""
        directory = base / label(output[:48-len(suffix)] + suffix)
        try:
            directory.mkdir()
            break
        except FileExistsError:
            if not auto_suffix:
                raise ValueError(f"Output '{output}' already exists; choose --auto-suffix") from None
    else:
        raise ValueError("No unused suffix available")
    for name, body in documents.items():
        with (directory / name).open("x", encoding="utf-8", newline="\n") as dest:
            dest.write(body)
    return directory.name


def list_reports():
    root = ROOT / "reports"
    try:
        if redirected(root) or not root.is_dir():
            raise ValueError("Unsafe reports/ directory")
    except FileNotFoundError:
        raise ValueError("Missing reports/ directory") from None
    found = False
    invalid = False
    for folder in sorted(root.iterdir()):
        try:
            label(folder.name)
        except argparse.ArgumentTypeError:
            continue
        if redirected(folder):
            print(f"Redirected folder refused: {folder.name}", file=sys.stderr)
            invalid = True
            continue
        if not folder.is_dir():
            continue
        # Inspect entry names only; never follow a link to decide the type.
        entries = {item.name for item in folder.iterdir()}
        if "dossier.json" not in entries and "diff.json" in entries:
            continue
        try:
            info = read_report(folder.name)
        except ValueError as exc:
            print(exc, file=sys.stderr)
            invalid = True
            continue
        print(folder.name, info["started_utc"], info["subject"], info["status"])
        found = True
    if not found:
        raise ValueError("No valid snapshots in reports/")
    return 2 if invalid else 0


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
    cli.add_argument("--verbose", action="store_true", help="Print runtime and stages to stderr")
    cli.add_argument("--auto-suffix", action="store_true", help="Use a new label on a name collision")
    opts = cli.parse_args(args)

    def log(message):
        if opts.verbose:
            print(message, file=sys.stderr)

    if opts.verbose:
        log(f"ReconTrace {__version__} / Python {sys.version.split()[0]}")
        for package in ("Pillow", "pypdf", "jsonschema"):
            log(f"{package} {version(package)}")
        log(f"Policy: {policy.PATH.absolute()}")
    if opts.auto_suffix and not opts.output_dir:
        cli.error("--auto-suffix requires --output-dir")
    if opts.diff or opts.list:
        if (opts.list and (opts.diff or opts.output_dir)) or any((
                opts.domain, opts.file, opts.dir, opts.simulate_timeout, opts.include_broken, opts.redact)):
            cli.error("Use --list alone or --diff BEFORE AFTER [--output-dir LABEL]")
        try:
            if opts.list:
                log("Listing snapshots")
                return list_reports()
            log("Reading and comparing snapshots")
            result = compare(*(read_report(n) for n in opts.diff))
            name = opts.output_dir or datetime.now(timezone.utc).strftime("diff-%Y%m%d-%H%M%S-%f")
            log("Writing comparison")
            documents = {
                "diff.html": comparison_html(result),
                "diff.json": json.dumps(result, indent=2) + "\n",
            }
            name = save(documents, name, opts.auto_suffix)
            print(f"{len(result['changes'])} differences | reports/{name}/diff.html")
            return 0
        except (ValueError, OSError) as exc:
            print(exc if isinstance(exc, ValueError) else "Cannot read or write reports/", file=sys.stderr)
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
        log("Collecting selected fixtures and exercise cards")
        dossier = run(opts.domain, names, opts.simulate_timeout)
    except (ValueError, OSError):
        cli.error("Check policy.json")
    folder = opts.output_dir or datetime.now(timezone.utc).strftime("review-%Y%m%d-%H%M%S-%f")
    try:
        log("Rendering and writing dossier")
        folder = save(render(dossier, opts.redact), folder, opts.auto_suffix)
    except (OSError, ValueError) as exc:
        print(exc if isinstance(exc, ValueError) else "Cannot write reports/", file=sys.stderr)
        return 2
    print(f"{dossier.status} | reports/{folder}/dossier.html")
    return 0 if dossier.status == Status.SUCCESS else 1


if __name__ == "__main__":
    sys.exit(main())
