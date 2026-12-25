from html import escape

from .sections import LIMIT, stamp, tables


STYLE = """
*{box-sizing:border-box}
body{margin:0 auto;padding:30px 4%;max-width:1180px;background:#f2f5f8;
color:#172d40;font:16px/1.5 system-ui,sans-serif}
header{background:#102a40;color:#eff8ff;border-radius:16px;padding:26px 30px}
header b{color:#7ce6ce;letter-spacing:2px;font-size:13px}
h1{font-size:clamp(23px,5vw,36px);margin:10px 0}
h2{font-size:20px;margin:32px 0 10px}
section{overflow:auto;background:white;border-radius:12px;border:1px solid #dfe7ed}
table{width:100%;border-collapse:collapse;font-size:15px;text-align:left}
th,td{padding:10px 16px;vertical-align:top;border-bottom:1px solid #e6ecf1}
th{background:#dce7ef}td:first-child{font-weight:600;white-space:nowrap}
td:last-child{min-width:215px;overflow-wrap:anywhere}
mark{font:600 13px monospace;padding:4px 8px;border-radius:5px;color:#245065;background:#e4edf5}
.SUCCESS{background:#d3f6eb;color:#075b4a}
.ERROR,.PARTIAL{background:#ffead8;color:#8d370b}
@media print{body{padding:0}header{color:#102a40;background:none;padding:0}
section{overflow:visible}table{font-size:10pt}td,th{padding:4px}tr,h2{break-inside:avoid}
h2{break-after:avoid}}
"""


def cell(text):
    if text in ("SUCCESS", "PARTIAL", "ERROR", "SKIPPED"):
        return f'<mark class="{text}">{text}</mark>'
    return escape(str(text))


def html_report(data):
    body = []
    for title, headers, rows in tables(data):
        body.append(f"<h2>{escape(title)}</h2><section><table><thead><tr>")
        body.extend(f'<th scope="col">{escape(h)}</th>' for h in headers)
        body.append("</tr></thead><tbody>")
        for row in rows:
            body.append("<tr>" + "".join(f"<td>{cell(v)}</td>" for v in row) + "</tr>")
        body.append("</tbody></table></section>")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ReconTrace | {escape(data['subject'])}</title><style>{STYLE}</style></head>
<body><header><b>RECONTRACE / RELEASE REVIEW</b>
<h1>{escape(data['subject'])} {cell(data['status'])}</h1>
{escape(stamp(data))}</header><p>{LIMIT}</p>
{''.join(body)}
</body></html>
"""
