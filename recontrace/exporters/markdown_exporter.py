from html import escape

from .sections import LIMIT, stamp, tables


def line(cells):
    parts = [escape(str(c)).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ")
             for c in cells]
    return "| " + " | ".join(parts) + " |"


def markdown(data):
    lines = [f"# ReconTrace / {data['subject']} / {data['status']}", "", stamp(data), "", LIMIT]
    for title, headers, rows in tables(data):
        lines.extend(["", f"## {title}", "", line(headers), line(["---"] * len(headers))])
        lines.extend(map(line, rows))
    return "\n".join(lines) + "\n"
