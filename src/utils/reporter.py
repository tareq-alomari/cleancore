"""
Reporter — generates HTML report after fix.
"""
from datetime import datetime
from src.core.scanner import FixResult


def generate_html(results: dict[str, list[FixResult]], output_path: str = "report.html"):
    rows = ""
    total, success, failed = 0, 0, 0
    for module, items in results.items():
        for r in items:
            total += 1
            icon = "✅" if r.success else "❌"
            color = "#d4edda" if r.success else "#f8d7da"
            restart = " ⚠️ Restart required" if r.requires_restart else ""
            rows += f'<tr style="background:{color}"><td>{icon}</td><td>{module}</td><td>{r.name}</td><td>{r.message}{restart}</td></tr>\n'
            if r.success:
                success += 1
            else:
                failed += 1

    html = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>CleanCore Report — DemoSoft</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 2rem; background: #f5f5f5; }}
    h1 {{ color: #2c3e50; }}
    .summary {{ display: flex; gap: 1rem; margin: 1rem 0; }}
    .card {{ padding: 1rem 2rem; border-radius: 8px; color: white; font-size: 1.2rem; }}
    .total {{ background: #3498db; }}
    .ok {{ background: #27ae60; }}
    .fail {{ background: #e74c3c; }}
    table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 8px; overflow: hidden; }}
    th {{ background: #2c3e50; color: white; padding: 0.75rem; text-align: right; }}
    td {{ padding: 0.6rem 0.75rem; border-bottom: 1px solid #eee; }}
  </style>
</head>
<body>
  <h1>🛡️ CleanCore Report <small style="font-size:0.5em;color:#888">by DemoSoft</small></h1>
  <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
  <div class="summary">
    <div class="card total">Total: {total}</div>
    <div class="card ok">✅ Success: {success}</div>
    <div class="card fail">❌ Failed: {failed}</div>
  </div>
  <table>
    <tr><th></th><th>Module</th><th>Item</th><th>Result</th></tr>
    {rows}
  </table>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    return output_path
