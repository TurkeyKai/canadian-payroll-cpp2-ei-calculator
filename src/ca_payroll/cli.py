"""CLI entrypoint for Canadian Payroll, CPP2 & EI Calculator."""

from __future__ import annotations

import argparse
import os
from ca_payroll.engine import compare_provinces
from ca_payroll.report import render_html_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Canadian Multi-Province Payroll, CPP2 & EI Calculator")
    parser.add_argument("--salary", type=float, default=110000.0)
    parser.add_argument("--out-html", default="docs/sample_report.html")
    args = parser.parse_args()

    comp = compare_provinces(args.salary)
    os.makedirs(os.path.dirname(args.out_html) or ".", exist_ok=True)
    with open(args.out_html, "w", encoding="utf-8") as f:
        f.write(render_html_report(comp))
    on = comp["provinces"]["ON"]
    print(f"CA Payroll (C${args.salary:,.0f}): ON Net=C${on['net_annual']:,.2f} (Biweekly C${on['net_biweekly']:,.2f}), CPP2=C${on['cpp2']:,.2f}")


if __name__ == "__main__":
    main()
