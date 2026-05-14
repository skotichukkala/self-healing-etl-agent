import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="ETL Agent Dashboard")

def load_results() -> dict:
    path = Path("data/etl_results.json")
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)

@app.get("/", response_class=HTMLResponse)
def dashboard():
    results = load_results()

    if not results:
        return "<h2 style='font-family:sans-serif;padding:2rem'>No results yet. Run python3 main.py first.</h2>"

    report = results["validation_report"]
    diagnosis = results["diagnosis"]
    fix_result = results["fix_result"]

    total = report["total_records"]
    valid = report["valid_records"]
    failed = report["failed_records"]
    auto_fixed = fix_result["auto_fixed"]
    escalated = fix_result["escalated"]
    drift_summary = report["drift_summary"]

    # Drift bars
    drift_bars = ""
    colors = {
        "type_mismatch": "#f59e0b",
        "constraint_violation": "#ef4444",
        "unexpected_column": "#8b5cf6",
        "missing_required_column": "#ec4899"
    }
    max_drift = max(drift_summary.values()) if drift_summary else 1
    for drift_type, count in drift_summary.items():
        pct = int((count / max_drift) * 100)
        color = colors.get(drift_type, "#64748b")
        drift_bars += f"""
        <div style="margin-bottom:1rem">
            <div style="display:flex;justify-content:space-between;margin-bottom:4px">
                <span style="font-size:0.875rem;color:#94a3b8">{drift_type.replace('_', ' ').title()}</span>
                <span style="font-size:0.875rem;color:#f8fafc;font-weight:600">{count}</span>
            </div>
            <div style="background:#1e293b;border-radius:99px;height:8px">
                <div style="background:{color};width:{pct}%;height:8px;border-radius:99px;transition:width 0.5s"></div>
            </div>
        </div>"""

    # Fix rows
    fix_rows = ""
    for fix in diagnosis.get("fixes", []):
        auto = "✅ Auto-fix" if fix["auto_fixable"] else "🚨 Manual"
        fix_rows += f"""
        <tr>
            <td>{fix['issue_type'].replace('_', ' ').title()}</td>
            <td>{auto}</td>
            <td style="color:#94a3b8;font-size:0.8rem">{fix['fix_strategy'][:100]}...</td>
        </tr>"""

    # Failed record rows
    failed_rows = ""
    for item in report["failed"][:8]:
        issues = ", ".join(set(i["type"].replace("_", " ") for i in item["issues"]))
        severity = "🔴" if any(i["severity"] == "critical" for i in item["issues"]) else "🟡"
        failed_rows += f"""
        <tr>
            <td>{item['record'].get('claim_id', 'N/A')}</td>
            <td>{item['record'].get('status', 'N/A')}</td>
            <td>{item['record'].get('claim_amount', 'N/A')}</td>
            <td>{severity} {issues}</td>
        </tr>"""

    escalation_banner = ""
    if diagnosis.get("escalation_required"):
        escalation_banner = f"""
        <div style="background:#7f1d1d;border:1px solid #ef4444;border-radius:12px;padding:1.25rem;margin-bottom:2rem">
            <div style="font-weight:600;color:#fca5a5;margin-bottom:0.5rem">🚨 Escalation Required</div>
            <div style="color:#fecaca;font-size:0.875rem">{diagnosis.get('escalation_reason', '')}</div>
        </div>"""

    html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>ETL Agent Dashboard</title>
    <meta http-equiv="refresh" content="15">
    <style>
        * {{ margin:0; padding:0; box-sizing:border-box; }}
        body {{ font-family:-apple-system,sans-serif; background:#0f172a; color:#e2e8f0; padding:2rem; }}
        h1 {{ font-size:1.5rem; color:#f8fafc; margin-bottom:0.25rem; }}
        .subtitle {{ color:#64748b; font-size:0.875rem; margin-bottom:2rem; }}
        .grid {{ display:grid; grid-template-columns:repeat(5,1fr); gap:1rem; margin-bottom:2rem; }}
        .card {{ background:#1e293b; border-radius:12px; padding:1.25rem; border:1px solid #334155; }}
        .card-label {{ font-size:0.75rem; color:#64748b; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:0.5rem; }}
        .card-value {{ font-size:1.75rem; font-weight:600; }}
        .green {{ color:#4ade80; }} .red {{ color:#f87171; }} .blue {{ color:#60a5fa; }}
        .yellow {{ color:#fbbf24; }} .purple {{ color:#a78bfa; }}
        .panel {{ background:#1e293b; border-radius:12px; padding:1.5rem; border:1px solid #334155; margin-bottom:2rem; }}
        h2 {{ font-size:0.875rem; color:#94a3b8; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:1.25rem; }}
        table {{ width:100%; border-collapse:collapse; }}
        th {{ text-align:left; font-size:0.75rem; color:#64748b; text-transform:uppercase; padding:0.5rem 0.75rem; background:#0f172a; }}
        td {{ padding:0.75rem; border-top:1px solid #334155; font-size:0.875rem; }}
        tr:hover td {{ background:#263548; }}
        .two-col {{ display:grid; grid-template-columns:1fr 1fr; gap:1rem; }}
        .diagnosis-box {{ background:#0f172a; border-radius:8px; padding:1rem; font-size:0.875rem; color:#94a3b8; line-height:1.6; margin-bottom:1rem; }}
        .badge {{ display:inline-block; padding:0.2rem 0.75rem; border-radius:99px; font-size:0.75rem; font-weight:600; }}
        .badge-green {{ background:#14532d; color:#4ade80; }}
        .badge-red {{ background:#7f1d1d; color:#f87171; }}
    </style>
</head>
<body>
    <h1>🔧 Self-Healing ETL Agent Dashboard</h1>
    <p class="subtitle">Insurance Claims Pipeline — Auto-refreshes every 15 seconds</p>

    {escalation_banner}

    <div class="grid">
        <div class="card">
            <div class="card-label">Total Records</div>
            <div class="card-value blue">{total}</div>
        </div>
        <div class="card">
            <div class="card-label">Valid</div>
            <div class="card-value green">{valid}</div>
        </div>
        <div class="card">
            <div class="card-label">Failed</div>
            <div class="card-value red">{failed}</div>
        </div>
        <div class="card">
            <div class="card-label">Auto-Fixed</div>
            <div class="card-value yellow">{auto_fixed}</div>
        </div>
        <div class="card">
            <div class="card-label">AI Confidence</div>
            <div class="card-value purple">{diagnosis['confidence']}%</div>
        </div>
    </div>

    <div class="two-col">
        <div class="panel">
            <h2>Drift Breakdown</h2>
            {drift_bars}
        </div>
        <div class="panel">
            <h2>AI Diagnosis</h2>
            <div class="diagnosis-box">{diagnosis['diagnosis']}</div>
            <div style="display:flex;gap:0.5rem;flex-wrap:wrap">
                <span class="badge {'badge-green' if diagnosis['fixable'] else 'badge-red'}">
                    {'✅ Auto-fixable' if diagnosis['fixable'] else '⚠️ Manual review needed'}
                </span>
                <span class="badge badge-green">⏱ {diagnosis['duration_seconds']}s</span>
                <span class="badge badge-green">🔤 {diagnosis['tokens_used']} tokens</span>
            </div>
        </div>
    </div>

    <div class="panel">
        <h2>Proposed Fixes</h2>
        <table>
            <thead><tr><th>Issue Type</th><th>Action</th><th>Strategy</th></tr></thead>
            <tbody>{fix_rows}</tbody>
        </table>
    </div>

    <div class="panel">
        <h2>Failed Records Sample</h2>
        <table>
            <thead><tr><th>Claim ID</th><th>Status</th><th>Amount</th><th>Issues</th></tr></thead>
            <tbody>{failed_rows}</tbody>
        </table>
    </div>
</body>
</html>"""
    return html

@app.get("/api/results")
def api_results():
    return load_results()