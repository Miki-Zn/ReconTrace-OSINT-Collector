# ReconTrace | Offline evidence lab

**v1.2.0** / Python 3.11+ / Synthetic data only

Which properties would you remove before sharing a file? What can you
conclude if one source failed? ReconTrace turns those questions into two
repeatable exercises. It reads real file formats, but every sample and
infrastructure record is invented. No live queries, server or credentials.

## Explore the results

Extract the repository and open [START_HERE.html](START_HERE.html) locally.
No installation is necessary to read the examples. On GitHub, use the
screenshots and [Markdown dossier](examples/draft/dossier.md).

[Draft](examples/draft/dossier.html) - all five intact files were read.
One PDF has contradictory date sequences. A successful read is not clearance
to publish.

![Collector counts, review pipeline and timeline](examples/dossier.png)

[Comparison](examples/diff.html) - a masked value is not a deletion.
The [partial case](examples/partial/dossier.md) adds an intentionally broken
sixth file and simulates a timeout. These are different exercises, not a
real organization's history.

![Review of changed, masked and unavailable evidence](examples/comparison.png)

## Run it

From the repository root with Python 3.11+ and a prepared local directory
of compatible wheels, including build tools and test dependencies:

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install --no-index --find-links ./wheelhouse ".[dev]"
recontrace --domain draft.invalid --dir tests/fixtures --output-dir draft
recontrace --domain reviewed.invalid --dir tests/fixtures --include-broken --simulate-timeout --redact --output-dir partial
```

The second run intentionally returns **1** and writes a partial dossier.
Continue with:

```sh
recontrace --list
recontrace --diff draft partial --output-dir comparison-ci
python3 -m pytest -q
python3 tools/smoke.py
python3 tools/check_links.py
```

Open `reports/comparison-ci/diff.html`. Use `--auto-suffix` with a named
output to preserve older runs. `--verbose` prints local diagnostics.
On Windows use `py -3.13 -m venv .venv` with an installed 3.13 interpreter,
activate `.venv\Scripts\Activate.ps1` in PowerShell, then use `python`
in place of `python3`. Wheels are not included.

[Technical specification](docs/SPEC.md) | [Changes](CHANGELOG.md) |
[MIT license](LICENSE) | [CI configuration](.github/workflows/ci.yml)
