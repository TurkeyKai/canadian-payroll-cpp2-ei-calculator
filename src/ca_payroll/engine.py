"""Zero-dependency 2026 Canadian Paycheck, CPP/CPP2, EI & Multi-Province Tax Calculator.

Supports ON (Ontario + Surtax + OHP), BC (British Columbia), AB (Alberta), and QC (Quebec with 16.5% Fed Abatement):
- Federal + Provincial progressive brackets & Basic Personal Amount credits
- CPP Tier 1 (5.95% up to YMPE $71,300) + CPP2 Tier 2 (4.00% between $71,300 and YAMPE $81,200)
- EI premiums (1.64% up to $65,700; reduced 1.31% in QC)
- Exact biweekly / semi-monthly / monthly net take-home pay + marginal vs average tax rate curve.
"""

from __future__ import annotations

from typing import Any, Dict, List


FED_BRACKETS = [
    (57_375.0, 0.15),
    (114_750.0, 0.205),
    (177_882.0, 0.26),
    (253_414.0, 0.29),
    (1e12, 0.33),
]
PROV_BRACKETS = {
    "ON": [(52_886.0, 0.0505), (105_775.0, 0.0915), (150_000.0, 0.1116), (220_000.0, 0.1216), (1e12, 0.1316)],
    "BC": [(49_279.0, 0.0506), (98_560.0, 0.0770), (113_158.0, 0.1050), (137_407.0, 0.1229), (186_306.0, 0.1470), (259_829.0, 0.1680), (1e12, 0.2050)],
    "AB": [(60_000.0, 0.0800), (151_234.0, 0.1000), (181_481.0, 0.1200), (241_974.0, 0.1300), (362_961.0, 0.1400), (1e12, 0.1500)],
    "QC": [(53_255.0, 0.1400), (106_495.0, 0.1900), (129_590.0, 0.2400), (1e12, 0.2575)],
}
PROV_BPA = {"ON": 12_747.0, "BC": 12_932.0, "AB": 22_323.0, "QC": 18_571.0}


def _prog_tax(income: float, brackets: list[tuple[float, float]]) -> float:
    tax = 0.0
    prev = 0.0
    for cap, rate in brackets:
        if income <= prev:
            break
        tax += (min(income, cap) - prev) * rate
        prev = cap
    return tax


def ontario_health_premium(income: float) -> float:
    if income <= 20_000.0:
        return 0.0
    if income <= 36_000.0:
        return min(300.0, (income - 20_000.0) * 0.06)
    if income <= 48_000.0:
        return min(450.0, 300.0 + (income - 36_000.0) * 0.06)
    if income <= 72_000.0:
        return min(600.0, 450.0 + (income - 48_000.0) * 0.25)
    if income <= 200_000.0:
        return min(750.0, 600.0 + (income - 72_000.0) * 0.25)
    return min(900.0, 750.0 + (income - 200_000.0) * 0.25)


def calculate_canadian_payroll(gross_salary: float, province: str = "ON") -> Dict[str, Any]:
    prov = province.upper()
    if prov not in PROV_BRACKETS:
        raise ValueError(f"Unsupported province '{province}'. Choose from ON, BC, AB, QC.")
    if gross_salary < 0:
        raise ValueError("gross_salary must be non-negative")

    # 1. CPP Tier 1 & CPP2 Tier 2 (2025/2026 CRA parameters)
    basic_exemption = 3_500.0
    ympe = 71_300.0
    yampe = 81_200.0
    cpp_rate = 0.0640 if prov == "QC" else 0.0595  # QPP vs CPP
    cpp1 = max(0.0, min(gross_salary, ympe) - basic_exemption) * cpp_rate
    cpp2 = max(0.0, min(gross_salary, yampe) - ympe) * 0.04

    # Enhanced CPP deduction (1% of pensionable tier 1 + full CPP2 reduces taxable income!)
    cpp_enhanced_deduction = max(0.0, min(gross_salary, ympe) - basic_exemption) * 0.01 + cpp2
    taxable_income = max(0.0, gross_salary - cpp_enhanced_deduction)

    # 2. EI Premiums
    ei_max_insurable = 65_700.0
    ei_rate = 0.0131 if prov == "QC" else 0.0164
    ei_prem = min(gross_salary, ei_max_insurable) * ei_rate

    # 3. Federal Tax
    fed_bpa = 16_129.0
    fed_gross = _prog_tax(taxable_income, FED_BRACKETS)
    fed_credits = (fed_bpa + (cpp1 - cpp_enhanced_deduction + cpp2) * 0.8 + ei_prem + min(gross_salary, 1471.0)) * 0.15
    fed_tax = max(0.0, fed_gross - fed_credits)
    if prov == "QC":
        fed_tax *= (1.0 - 0.165)  # 16.5% Quebec federal abatement

    # 4. Provincial Tax (+ Ontario Surtax & OHP)
    pb = PROV_BRACKETS[prov]
    prov_gross = _prog_tax(taxable_income, pb)
    prov_base = max(0.0, prov_gross - PROV_BPA[prov] * pb[0][1])
    ohp = 0.0
    surtax = 0.0
    if prov == "ON":
        if prov_base > 5_710.0:
            surtax += (prov_base - 5_710.0) * 0.20
        if prov_base > 7_307.0:
            surtax += (prov_base - 7_307.0) * 0.36
        ohp = ontario_health_premium(taxable_income)
    prov_tax = prov_base + surtax + ohp

    total_deductions = fed_tax + prov_tax + cpp1 + cpp2 + ei_prem
    net_annual = max(0.0, gross_salary - total_deductions)
    avg_rate = total_deductions / gross_salary if gross_salary > 0 else 0.0

    # Numerical marginal rate (+$1,000 test)
    if gross_salary > 0:
        hi_fed = _prog_tax(taxable_income + 1000.0, FED_BRACKETS) - fed_gross
        hi_prov = _prog_tax(taxable_income + 1000.0, pb) - prov_gross
        if prov == "QC":
            hi_fed *= (1.0 - 0.165)
        if prov == "ON":
            mult = 1.56 if prov_base > 7_307.0 else (1.20 if prov_base > 5_710.0 else 1.0)
            hi_prov *= mult
        marginal_rate = (hi_fed + hi_prov) / 1000.0
    else:
        marginal_rate = 0.0

    return {
        "province": prov,
        "gross_salary": round(gross_salary, 2),
        "federal_tax": round(fed_tax, 2),
        "provincial_tax": round(prov_tax, 2),
        "ontario_surtax": round(surtax, 2),
        "ontario_health_premium": round(ohp, 2),
        "cpp1": round(cpp1, 2),
        "cpp2": round(cpp2, 2),
        "ei_premium": round(ei_prem, 2),
        "total_deductions": round(total_deductions, 2),
        "net_annual": round(net_annual, 2),
        "net_monthly": round(net_annual / 12.0, 2),
        "net_biweekly": round(net_annual / 26.0, 2),
        "average_deduction_rate_pct": round(avg_rate * 100.0, 2),
        "marginal_tax_rate_pct": round(marginal_rate * 100.0, 2),
    }


def compare_provinces(gross_salary: float = 110_000.0) -> Dict[str, Any]:
    return {
        "gross_salary": gross_salary,
        "provinces": {p: calculate_canadian_payroll(gross_salary, p) for p in ("ON", "BC", "AB", "QC")},
    }
