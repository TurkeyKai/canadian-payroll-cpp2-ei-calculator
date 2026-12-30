"""Warm editorial SVG HTML report generator for Canadian Payroll, CPP2 & EI Calculator."""

from __future__ import annotations

from typing import Any, Dict

SHELL = '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8" />\n<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n<title>{title}</title>\n<style>\n  :root {{\n    --bg: #fbf7f0;\n    --card: #fffdf8;\n    --ink: #241f1a;\n    --muted: #6c6258;\n    --accent: #b85d2b;\n    --accent2: #2d6a4f;\n    --border: #e6dccf;\n  }}\n  * {{ box-sizing: border-box; }}\n  body {{\n    margin: 0; padding: 32px 18px;\n    background: var(--bg); color: var(--ink);\n    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Georgia, serif;\n    line-height: 1.6;\n  }}\n  .wrap {{ max-width: 980px; margin: 0 auto; }}\n  header {{ border-bottom: 2px solid var(--border); padding-bottom: 18px; margin-bottom: 24px; }}\n  .eyebrow {{ text-transform: uppercase; letter-spacing: 0.12em; font-size: 12px; color: var(--accent); font-weight: 700; }}\n  h1 {{ margin: 6px 0 8px; font-size: 30px; }}\n  .sub {{ color: var(--muted); margin: 0; font-size: 15px; }}\n  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 14px; margin: 22px 0; }}\n  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; }}\n  .kpi .lbl {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}\n  .kpi .val {{ font-size: 24px; font-weight: 700; margin-top: 4px; color: var(--ink); }}\n  .kpi .note {{ font-size: 12px; color: var(--accent2); margin-top: 2px; }}\n  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 22px; margin-bottom: 20px; }}\n  h2 {{ margin: 0 0 12px; font-size: 19px; color: var(--accent); }}\n  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}\n  th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); }}\n  th {{ color: var(--muted); font-size: 12px; text-transform: uppercase; }}\n  .memo {{ white-space: pre-wrap; background: #f6efe4; padding: 16px; border-left: 4px solid var(--accent); border-radius: 8px; font-size: 14px; }}\n  footer {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 28px; }}\n</style>\n</head>\n<body>\n<div class="wrap">\n  <header>\n    <div class="eyebrow">{eyebrow}</div>\n    <h1>{title}</h1>\n    <p class="sub">{subtitle}</p>\n  </header>\n  <section class="kpis">{kpi_html}</section>\n  {body_html}\n  <footer>Generated with zero-dependency Python · Kai Teng (TurkeyKai) Quantitative &amp; Actuarial Portfolio</footer>\n</div>\n</body>\n</html>\n'


def build_prov_svg(comp: Dict[str, Any]) -> str:
    provs = list(comp["provinces"].values())
    w, h = 860, 220
    pad_l, pad_b = 58, 36
    max_v = comp["gross_salary"] or 1.0
    bw = (w - pad_l - 24) / len(provs)
    parts = [f'<line x1="{pad_l}" y1="{h-pad_b}" x2="{w-18}" y2="{h-pad_b}" stroke="#cbbba7" stroke-width="1.5"/>']
    for i, r in enumerate(provs):
        hn = (r["net_annual"] / max_v) * 140.0
        ht = (r["total_deductions"] / max_v) * 140.0
        x = pad_l + i * bw + 26
        parts.append(f'<rect x="{x:.1f}" y="{h-pad_b-hn:.1f}" width="{(bw-60)/2:.1f}" height="{hn:.1f}" rx="4" fill="#2d6a4f"/>')
        parts.append(f'<rect x="{x+(bw-60)/2+6:.1f}" y="{h-pad_b-ht:.1f}" width="{(bw-60)/2:.1f}" height="{ht:.1f}" rx="4" fill="#b85d2b"/>')
        parts.append(f'<text x="{x+(bw-54)/2:.1f}" y="{h-14}" text-anchor="middle" font-size="12" font-weight="700" fill="#241f1a">{r["province"]} (Net ${r["net_annual"]:,.0f})</text>')
    return f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#f9f4eb;border-radius:10px">' + "".join(parts) + "</svg>"


def render_html_report(comp: Dict[str, Any]) -> str:
    on = comp["provinces"]["ON"]
    kpis = [
        ("Ontario Net Annual", f"C${on['net_annual']:,.2f}", f"Gross C${on['gross_salary']:,.0f}"),
        ("Biweekly Paycheck", f"C${on['net_biweekly']:,.2f}", f"Monthly C${on['net_monthly']:,.2f}"),
        ("CPP1 + CPP2 + EI", f"C${on['cpp1']+on['cpp2']+on['ei_premium']:,.2f}", f"CPP2 = C${on['cpp2']:,.2f}"),
        ("Avg / Marginal Rate", f"{on['average_deduction_rate_pct']:.1f}% / {on['marginal_tax_rate_pct']:.1f}%", "ON incl. Surtax & OHP"),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="lbl">{a}</div><div class="val">{b}</div><div class="note">{c}</div></div>'
        for a, b, c in kpis
    )
    rows = "".join(
        f"<tr><td><b>{r['province']}</b></td><td>C${r['federal_tax']:,.2f}</td><td>C${r['provincial_tax']:,.2f}</td><td>C${r['cpp1']+r['cpp2']:,.2f}</td><td>C${r['ei_premium']:,.2f}</td><td><b>C${r['net_annual']:,.2f}</b></td><td>C${r['net_biweekly']:,.2f}</td></tr>"
        for r in comp["provinces"].values()
    )
    body = f"""
  <div class="card">
    <h2>Net Take-Home Pay vs Total Deductions Across ON, BC, AB &amp; QC</h2>
    {build_prov_svg(comp)}
  </div>
  <div class="card">
    <h2>Multi-Province Canadian Paycheck Breakdown (Gross C${comp['gross_salary']:,.0f})</h2>
    <table>
      <tr><th>Province</th><th>Federal Tax</th><th>Provincial Tax</th><th>CPP/QPP (1+2)</th><th>EI</th><th>Net Annual</th><th>Biweekly Pay</th></tr>
      {rows}
    </table>
  </div>
"""
    return SHELL.format(
        eyebrow="Canadian Personal Finance · 2026 Federal + ON / BC / AB / QC Payroll",
        title="Canadian Paycheck, CPP2 &amp; EI Multi-Province Report",
        subtitle="Exact CRA CPP Tier 1 + CPP2 Tier 2, EI caps, Ontario Surtax + OHP, and Quebec federal abatement.",
        kpi_html=kpi_html,
        body_html=body,
    )
