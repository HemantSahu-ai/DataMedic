from datetime import datetime
from pathlib import Path


def _profile_html(info):
    rows = ""
    for name, d in info["columns"].items():
        rows += (
            f"<tr><td>{name}</td><td>{d['dtype']}</td>"
            f"<td>{d['missing']} ({d['missing_pct']}%)</td><td>{d['unique']}</td></tr>"
        )
    return (
        f"<p>Rows: {info['rows']} | Columns: {info['cols']} | "
        f"Duplicates: {info['duplicates']}</p>"
        "<table border='1' cellpadding='6'>"
        "<tr><th>Column</th><th>Type</th><th>Missing</th><th>Unique</th></tr>"
        f"{rows}</table>"
    )


def save_report(before, after, log, analysis, out_dir="data/reports"):
    """Write an HTML report and return its path."""
    Path(out_dir).mkdir(parents=True, exist_ok=True)

    log_items = "".join(f"<li>{line}</li>" for line in log)
    summary_html = analysis["summary"].to_html()

    html = f"""<html>
<head><title>DataMedic Report</title></head>
<body style="font-family: sans-serif; margin: 30px;">
<h1>DataMedic Report</h1>
<p>Generated: {datetime.now():%Y-%m-%d %H:%M}</p>
<h2>Before cleaning</h2>{_profile_html(before)}
<h2>Cleaning steps</h2><ul>{log_items}</ul>
<h2>After cleaning</h2>{_profile_html(after)}
<h2>Summary statistics</h2>{summary_html}
</body></html>"""

    path = Path(out_dir) / "report.html"
    path.write_text(html, encoding="utf-8")
    return path
