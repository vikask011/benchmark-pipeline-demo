import json
import os
from datetime import datetime


def generate_html_report(metrics, status, diff, simulator, size, runs, history):
    os.makedirs("reports", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = f"reports/report_{simulator}_{timestamp}.html"

    run_rows = "".join(
        f"<tr><td>Run {i+1}</td><td>{t:.4f}s</td></tr>"
        for i, t in enumerate(metrics["all_times"])
    )

    # Last 5 history entries for this simulator
    past = [h for h in history if h.get("simulator") == simulator][-5:]
    hist_rows = "".join(
        f"<tr><td>{h.get('timestamp','')[:19]}</td>"
        f"<td>{h.get('size','')}</td>"
        f"<td>{h.get('time',0):.4f}s</td></tr>"
        for h in past
    )

    diff_display = f"{diff:+.2f}%" if diff != 0 else "—"
    regression_banner = ""
    if "REGRESSION" in status:
        regression_banner = '<div class="banner regression">⚠️ REGRESSION DETECTED — performance degraded beyond threshold</div>'
    elif "Faster" in status:
        regression_banner = '<div class="banner ok">✅ Performance improved from last run</div>'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Benchmark Report — {simulator}</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

  :root {{
    --bg: #0d0f14;
    --surface: #161a22;
    --border: #252b38;
    --accent: #00e5ff;
    --warn: #ffb300;
    --danger: #ff3d57;
    --ok: #00e676;
    --text: #e0e6f0;
    --muted: #6b7794;
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Syne', sans-serif;
    background: var(--bg);
    color: var(--text);
    padding: 40px;
    min-height: 100vh;
  }}

  header {{
    border-bottom: 1px solid var(--border);
    padding-bottom: 24px;
    margin-bottom: 32px;
  }}
  header h1 {{
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.5px;
    color: var(--accent);
  }}
  header p {{
    color: var(--muted);
    font-size: 0.9rem;
    margin-top: 4px;
    font-family: 'JetBrains Mono', monospace;
  }}

  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin-bottom: 32px;
  }}
  .card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 20px;
  }}
  .card .label {{
    font-size: 0.75rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 8px;
    font-family: 'JetBrains Mono', monospace;
  }}
  .card .value {{
    font-size: 1.6rem;
    font-weight: 700;
    color: var(--accent);
    font-family: 'JetBrains Mono', monospace;
  }}
  .card .sub {{
    font-size: 0.8rem;
    color: var(--muted);
    margin-top: 4px;
  }}

  .banner {{
    padding: 12px 20px;
    border-radius: 8px;
    font-weight: 700;
    margin-bottom: 24px;
    font-size: 0.95rem;
  }}
  .banner.regression {{ background: rgba(255,61,87,0.12); border: 1px solid var(--danger); color: var(--danger); }}
  .banner.ok {{ background: rgba(0,230,118,0.08); border: 1px solid var(--ok); color: var(--ok); }}

  h2 {{
    font-size: 1rem;
    font-weight: 700;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 12px;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.875rem;
    margin-bottom: 32px;
  }}
  th {{
    text-align: left;
    color: var(--muted);
    font-weight: 400;
    padding: 10px 14px;
    border-bottom: 1px solid var(--border);
  }}
  td {{
    padding: 10px 14px;
    border-bottom: 1px solid var(--border);
    color: var(--text);
  }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: rgba(255,255,255,0.02); }}

  footer {{
    margin-top: 48px;
    color: var(--muted);
    font-size: 0.8rem;
    font-family: 'JetBrains Mono', monospace;
    border-top: 1px solid var(--border);
    padding-top: 16px;
  }}
</style>
</head>
<body>
<header>
  <h1>⚡ Benchmark Report</h1>
  <p>Simulator: {simulator.upper()} &nbsp;|&nbsp; Size: {size} &nbsp;|&nbsp; Runs: {runs} &nbsp;|&nbsp; Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
</header>

{regression_banner}

<div class="grid">
  <div class="card">
    <div class="label">Avg Time</div>
    <div class="value">{metrics['time']:.4f}s</div>
    <div class="sub">over {runs} runs</div>
  </div>
  <div class="card">
    <div class="label">Memory</div>
    <div class="value">{metrics['memory_mb']:.2f} MB</div>
    <div class="sub">avg delta</div>
  </div>
  <div class="card">
    <div class="label">Min / Max</div>
    <div class="value">{metrics['min_time']:.4f}s</div>
    <div class="sub">max: {metrics['max_time']:.4f}s</div>
  </div>
  <div class="card">
    <div class="label">vs Last Run</div>
    <div class="value" style="color: {'var(--ok)' if diff < 0 else 'var(--danger)' if abs(diff) > 10 else 'var(--warn)'}">{diff_display}</div>
    <div class="sub">{status}</div>
  </div>
</div>

<h2>Individual Runs</h2>
<table>
  <thead><tr><th>Run</th><th>Time</th></tr></thead>
  <tbody>{run_rows}</tbody>
</table>

<h2>Run History — {simulator.upper()}</h2>
<table>
  <thead><tr><th>Timestamp</th><th>Size</th><th>Avg Time</th></tr></thead>
  <tbody>{hist_rows if hist_rows else '<tr><td colspan="3" style="color:var(--muted)">No history yet</td></tr>'}</tbody>
</table>

<footer>ESD Benchmark Pipeline Demo &nbsp;|&nbsp; EBRAINS GSoC 2026</footer>
</body>
</html>"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    return filepath