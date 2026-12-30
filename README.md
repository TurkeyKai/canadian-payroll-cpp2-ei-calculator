# Canadian Multi-Province Payroll, CPP2 & EI Calculator (`canadian-payroll-cpp2-ei-calculator`)

> **Zero-dependency Python paycheck & tax engine** for **Ontario (ON), British Columbia (BC), Alberta (AB), and Quebec (QC)** covering CRA **CPP Tier 1 + CPP2 Tier 2**, **EI insurable ceilings**, **Ontario Surtax & Health Premium (OHP)**, **Quebec 16.5% federal abatement**, and exact biweekly/monthly net take-home pay.
>
> **加拿大四省（ON / BC / AB / QC）税后工资、CPP2 与 EI 精确计算器**：涵盖最新 CRA CPP 第一档与第二档（CPP2）、EI 上限、安省附加税与医疗保费（OHP）、魁省联邦减免，一键对比四省实际到手年薪与双周薪资。

---

## Quick Start / 快速上手
```bash
PYTHONPATH=src python3 -m ca_payroll.cli --salary 110000 --out-html docs/sample_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
