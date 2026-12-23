from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import html
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent

def reconciliation():
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
            CREATE TABLE invoices(id INTEGER PRIMARY KEY, account TEXT, amount_cents INTEGER);
            CREATE TABLE payments(id INTEGER PRIMARY KEY, invoice_id INTEGER, amount_cents INTEGER);
            INSERT INTO invoices VALUES
                (1,'Northstar Enterprise',4800000),(2,'Waverly Growth',3245000),
                (3,'Meridian Partners',2800000),(4,'Union Teams',2000000);
            INSERT INTO payments VALUES
                (1,1,3000000),(2,1,1800000),(3,2,3245000),(4,3,2800000),(5,4,2000000);
        """)
        return db.execute((ROOT / "revenue.sql").read_text(encoding="utf-8-sig")).fetchall()

def money(cents):
    return f"${cents / 100:,.0f}"

def dashboard():
    accounts = reconciliation()
    billed = sum(row[1] for row in accounts)
    collected = sum(row[2] for row in accounts)
    variance = billed - collected
    status = "Variance detected" if variance else "All accounts reconciled"
    tone = "bad" if variance else "good"
    rows = "".join(
        f'<tr><td><strong>{html.escape(account)}</strong></td><td>{money(b)}</td>'
        f'<td>{money(c)}</td><td class="{"bad" if b != c else "muted"}">{money(b-c)}</td>'
        f'<td><span class="pill {"bad" if b != c else "good"}">{"Mismatch" if b != c else "Matched"}</span></td></tr>'
        for account,b,c in accounts
    )
    max_value = max(billed, collected)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Ledger — Revenue reconciliation</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font:15px system-ui,Segoe UI,sans-serif;color:#162335;background:#eef2f6}}
.shell{{display:grid;grid-template-columns:160px 1fr;min-height:100vh}}aside{{background:#10243d;color:#b5c7dc;padding:25px 17px}}
.brand{{font-size:25px;color:#fff;letter-spacing:-1px;font-weight:800;margin:0 0 39px}}.brand span{{color:#79b4fb}}aside p{{font-size:11px;letter-spacing:1.6px;margin:21px 0 9px;color:#8297b2;font-weight:700}}
.nav{{padding:11px 8px;border-radius:5px;margin:4px 0;font-weight:500}}.active{{background:#25425f;color:#fff}}
main{{padding:25px 27px 18px;max-width:1200px}}header{{display:flex;align-items:center;justify-content:space-between;margin-bottom:20px}}
h1{{font-size:30px;letter-spacing:-1.1px;margin:0 0 5px}}.sub{{color:#68788c;font-size:14px}}.date{{border:1px solid #d6dfe8;padding:8px 12px;background:white;border-radius:5px;color:#536477;font-weight:600}}
.metrics{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:14px}}.card,.panel{{background:white;border:1px solid #dce4ed;border-radius:8px}}
.card{{padding:15px 15px 14px}}.key{{color:#64758a;font-size:13px;font-weight:600}}.val{{font-size:34px;line-height:1.3;font-weight:760;letter-spacing:-1.4px;margin:7px 0 1px}}
.hint{{font-size:12px;color:#7c8999}}.good{{color:#087858}}.bad{{color:#c0354d}}.muted{{color:#77879a}}
.status{{display:flex;align-items:center;justify-content:space-between;border:1px solid #e2e9f1;border-radius:6px;background:#fff;padding:9px 14px;margin-bottom:14px}}
.status b{{font-size:15px}}.status span{{font-size:12px;color:#68788c}}
.chart{{display:grid;grid-template-columns:120px 1fr 100px;align-items:center;gap:11px 12px;padding:14px 16px}}.chartLabel{{font-weight:600;font-size:13px}}.track{{height:15px;border-radius:3px;background:#eff3f7;overflow:hidden}}.bar{{height:100%;border-radius:3px;background:#3269aa}}.cash{{background:#20a181}}.right{{text-align:right;font-weight:650;font-size:13px}}
.panel{{overflow:hidden;margin-bottom:14px}}.panelhead{{padding:12px 16px;border-bottom:1px solid #e5ebf2;display:flex;justify-content:space-between;align-items:center;font-weight:700}}.panelhead span{{font-size:12px;font-weight:500;color:#6f8195}}
table{{width:100%;border-collapse:collapse;text-align:left;font-size:13px}}th{{color:#667991;font-size:11px;font-weight:650;background:#f8fafc;text-transform:uppercase;letter-spacing:.3px}}th,td{{padding:11px 13px;border-bottom:1px solid #edf1f5}}td:nth-child(2),td:nth-child(3),td:nth-child(4){{white-space:nowrap;font-variant-numeric:tabular-nums}}
.pill{{display:inline-block;border-radius:5px;padding:4px 8px;font-size:11px;font-weight:700}}.pill.good{{background:#e2f5ee}}.pill.bad{{background:#fbe5e8}}
</style></head><body><div class="shell"><aside><div class="brand">ledger<span>.</span></div>
<p>FINANCE OPS</p><div class="nav">Overview</div><div class="nav active">Reconciliation</div><div class="nav">Invoices</div><div class="nav">Payments</div>
<p>WORKSPACE</p><div class="nav">Demo environment</div></aside><main>
<header><div><h1>Revenue reconciliation</h1><div class="sub">Invoice and payment ledger · synthetic data</div></div><div class="date">This month</div></header>
<div class="metrics"><div class="card"><div class="key">Billed revenue</div><div class="val">{money(billed)}</div><div class="hint">Invoice totals</div></div>
<div class="card"><div class="key">Cash collected</div><div class="val">{money(collected)}</div><div class="hint">Payment events</div></div>
<div class="card"><div class="key">Unreconciled variance</div><div class="val {tone}">{money(variance)}</div><div class="hint">Billed − collected</div></div></div>
<div class="status"><b class="{tone}">{status}</b><span>4 customer accounts</span></div>
<div class="panel"><div class="panelhead">Revenue vs. collections <span>USD</span></div><div class="chart">
<div class="chartLabel">Billed</div><div class="track"><div class="bar" style="width:{billed/max_value*100:.1f}%"></div></div><div class="right">{money(billed)}</div>
<div class="chartLabel">Collected</div><div class="track"><div class="bar cash" style="width:{collected/max_value*100:.1f}%"></div></div><div class="right">{money(collected)}</div>
</div></div><div class="panel"><div class="panelhead">Account reconciliation <span>4 accounts</span></div>
<table><thead><tr><th>Account</th><th>Billed</th><th>Collected</th><th>Variance</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table></div>
</main></div></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] != "/":
            self.send_error(404)
            return
        body = dashboard().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 3000), Handler).serve_forever()
