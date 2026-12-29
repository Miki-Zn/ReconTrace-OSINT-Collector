from base64 import b64encode
from collections import Counter
from datetime import datetime
from hashlib import sha256
from html import escape
from pathlib import Path

from .. import __version__
from .sections import LIMIT, tables

STYLE = Path(__file__).with_name("view.css").read_text(encoding="utf-8")
FILTER = """const search = document.querySelector('input'), menu = document.querySelector('select');
const rows = Array.from(document.querySelectorAll('tbody tr'));
function filter(){
 const q=search.value.toLowerCase().trim();
 let shown=0;
 for(const row of rows){
   row.hidden = !(row.textContent.toLowerCase().includes(q) &&
     (!menu.value || row.dataset.kind===menu.value));
   if(!row.hidden) shown++;
 }
 document.querySelector('output').textContent=shown+' / '+rows.length+' rows';
}
search.addEventListener('input',filter);
menu.addEventListener('change',filter);
filter();
document.querySelector(".tools").hidden=false;"""
HASH = b64encode(sha256(FILTER.encode()).digest()).decode()
STATES = ("SUCCESS", "PARTIAL", "ERROR", "SKIPPED")
KINDS = ("Status", "Changed", "Added", "Removed", "Masked", "Unknown")


def pill(text):
    if text in STATES + KINDS:
        return f'<span class="pill {text}">{text}</span>'
    return escape(str(text))


def cards(counts, names):
    return '<div class="grid">' + "".join(
        f'<div class="card {name}"><b>{name.upper()}</b><strong>{counts[name]}</strong></div>'
        for name in names) + '</div>'


def table(title, headers, rows, diff=False):
    out = [f'<section><div class="title"><h2>{escape(title)}</h2><small>{len(rows)} rows</small></div>',
           '<div class="scroll"><table><thead><tr>']
    out.extend(f'<th scope="col">{escape(h)}</th>' for h in headers)
    out.append('</tr></thead><tbody>')
    for row in rows:
        kind = row[0] if diff else next((v for v in row if v in STATES), "")
        out.append(f'<tr data-kind="{escape(kind)}">' + ''.join(
            f'<td>{pill(v)}</td>' for v in row) + '</tr>')
    out.append('</tbody></table></div></section>')
    return "".join(out)


def page(title, intro, top, body, diff=False):
    labels = KINDS if diff else STATES
    options = "".join(f'<option>{item}</option>' for item in labels)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'sha256-{HASH}'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ReconTrace | {escape(title)}</title><style>{STYLE}</style></head>
<body class="{'diff' if diff else 'report'}"><header><div class="bar"><div class="brand">
<svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true">
<g fill="none" stroke="#78e6cf" stroke-width="2.5"><circle cx="14" cy="14" r="11"/>
<circle cx="14" cy="14" r="5"/><path d="M22 22L30 30M14 0V8M0 14H8"/></g></svg>
ReconTrace <span class="release">v{__version__}</span></div><small>SYNTHETIC / OFFLINE</small></div></header>
<main><div class="eyebrow">{'SNAPSHOT COMPARISON' if diff else 'RELEASE REVIEW'}</div>
{intro}{top}
<div class="tools" hidden><input type="search" aria-label="Filter table rows" placeholder="Filter table rows...">
<select aria-label="Row category"><option value="">All rows</option>{options}</select>
<output aria-live="polite"></output></div>
{body}<footer>{LIMIT} Filters affect tables only.</footer></main>
<script>{FILTER}</script></body></html>
"""


def flow(compact=False, diff=False):
    layout = "compact" if compact else "wide"
    bounds = "0 0 490 108" if compact else "0 0 1020 52"
    stages = (("Read snapshots", "Check schema", "Compare fields", "Local exports") if diff else
              ("Fixture selection", "Integrity check", "Evidence review", "Local exports"))
    parts = [f'<div class="scroll"><svg class="flow {layout}" viewBox="{bounds}" role="img" '
             f'aria-label="Pipeline: {", ".join(stages)}">']
    for i, stage in enumerate(stages):
        x = (i % 2 if compact else i) * 264
        parts.append(f'<g transform="translate(0 {56 if compact and i >= 2 else 0})">')
        parts.append(f'<rect x="{x}" y="3" width="226" height="46" rx="8" fill="#e1eeef"/>'
                     f'<text x="{x+16}" y="31" fill="#006e64" font-size="15" font-weight="600">'
                     f'0{i+1} &#160; {stage}</text>')
        if i < 3 and not (compact and i == 1):
            parts.append(f'<path d="M{x+233} 26h23l-6 -6m6 6l-6 6" fill="none" stroke="#507486" stroke-width="2"/>')
        parts.append("</g>")
    return "".join(parts) + "</svg></div>"


def timeline(files, masked):
    if not files:
        return ""
    rows = []
    warning = False
    for row in files:
        fields = row.get("fields", {})
        for source, start, end in (("PDF Info", "created", "modified"),
                                   ("XMP", "xmp_created", "xmp_modified"),
                                   ("EXIF", "original", "modified")):
            if start not in fields or end not in fields:
                continue
            label = f'<div><strong>{escape(row["file"])}</strong><small>{source}</small></div>'
            if masked:
                rows.append(f'<div class="timeline">{label}<span>Values withheld</span><span>Not displayed</span></div>')
                continue
            parse = (lambda s: datetime.strptime(s, "%Y:%m:%d %H:%M:%S")) if source == "EXIF" else datetime.fromisoformat
            a, b = parse(fields[start]), parse(fields[end])
            reverse = b < a
            warning |= reverse
            points = sorted([(a, "Created" if source != "EXIF" else "Original"), (b, "Modified")])
            ends = [f'<span>{name}<time>{dt:%Y-%m-%d %H:%M:%S}</time></span>' for dt, name in points]
            caption = "Check date order" if reverse else "In sequence"
            zone = "UTC" if a.tzinfo else "Offset unknown"
            rows.append(f'<div class="timeline">{label}<div class="track {"warn" if reverse else ""}">'
                        f'{ends[0]}<i></i>{ends[1]}</div><div class="{"warn" if reverse else ""}">'
                        f'{caption}<time>{zone}</time></div></div>')
    if not rows:
        return ""
    note = ('<div class="note">Modified precedes created. Check clocks and export history; '
            'date order alone does not establish tampering.</div>') if warning else ""
    return ('<section><div class="title"><h2>Metadata timeline</h2>'
            '<small>Earlier to later / independent scales</small></div>' + "".join(rows) + note + '</section>')


def html_report(data):
    title = data["subject"]
    intro = f'<div class="head"><h1>{escape(title)}</h1>{pill(data["status"])}</div>'
    mode = "Values withheld" if data["redacted"] else "Fixture values shown"
    intro += f'<p>{escape(data["started_utc"])} &nbsp; / &nbsp; {mode} &nbsp; / &nbsp; Collector counts</p>'
    files = data["results"][3]["data"].get("files", [])
    top = cards(Counter(r["status"] for r in data["results"]), STATES) + flow() + flow(True)
    top += timeline(files, data["redacted"])
    return page(title, intro, top, "".join(table(*group) for group in tables(data)))


def comparison_html(diff):
    intro = '<h1>Snapshot changes</h1><p>Added and removed refer to report contents, not real-world events.</p>'
    runs = []
    for side, run in zip(("BEFORE", "AFTER"), diff["runs"]):
        runs.append(f'<div class="run"><div><div class="tag">{side}</div><strong>{escape(run["subject"])}</strong>'
                    f'<small>{escape(run["started_utc"])}</small></div>{pill(run["status"])}</div>')
    top = '<div class="runs">' + "".join(runs) + '</div>'
    rows = diff["changes"]
    counts = Counter(row[0] for row in rows)
    top += cards(counts, ("Status", "Changed", "Masked", "Unknown"))
    top += flow(diff=True) + flow(True, True)
    top += f'<p>{len(rows)} differences &middot; Added: {counts["Added"]} &middot; Removed: {counts["Removed"]}</p>'
    if diff["mask_values"]:
        top += '<div class="note">Redaction applies to both sides. Masked does not imply a value changed.</div>'
    if diff["runs"][0]["subject"] != diff["runs"][1]["subject"]:
        top += '<p>Different exercises selected. Do not interpret this as a history of one subject.</p>'
    body = table("Differences", ("Category", "Field", "Before", "After"), rows, True)
    if not rows:
        body = "<section class=\"title\">No comparable changes found.</section>"
    for side, run in zip(("Before", "After"), diff["runs"]):
        manifest = [(r["file"], ", ".join(r.get("flags", [])) or "-", r["expected_sha256"])
                    for r in run["fixtures"]]
        if manifest:
            body += table(side + " / fixture inventory", ("Fixture", "Flags", "Expected SHA-256"), manifest)
    return page("Compare", intro, top, body, True)
