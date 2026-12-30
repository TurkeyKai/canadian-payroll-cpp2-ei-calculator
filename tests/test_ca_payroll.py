import unittest
from ca_payroll.engine import calculate_canadian_payroll, compare_provinces, ontario_health_premium
from ca_payroll.report import render_html_report


class TestCAPayroll(unittest.TestCase):
    def test_cpp2_triggers_above_ympe_and_caps_at_yampe(self):
        low = calculate_canadian_payroll(60_000.0, "ON")
        high = calculate_canadian_payroll(120_000.0, "ON")
        self.assertEqual(low["cpp2"], 0.0)
        self.assertAlmostEqual(high["cpp2"], (81_200.0 - 71_300.0) * 0.04, places=2)

    def test_ei_caps_at_max_insurable_earnings(self):
        r1 = calculate_canadian_payroll(80_000.0, "ON")
        r2 = calculate_canadian_payroll(180_000.0, "ON")
        self.assertEqual(r1["ei_premium"], r2["ei_premium"])

    def test_quebec_federal_abatement_reduces_fed_tax(self):
        on = calculate_canadian_payroll(100_000.0, "ON")
        qc = calculate_canadian_payroll(100_000.0, "QC")
        self.assertLess(qc["federal_tax"], on["federal_tax"])

    def test_ontario_surtax_and_ohp_applied(self):
        r = calculate_canadian_payroll(160_000.0, "ON")
        self.assertGreater(r["ontario_surtax"], 0.0)
        self.assertEqual(r["ontario_health_premium"], 750.0)
        self.assertEqual(ontario_health_premium(250_000.0), 900.0)

    def test_net_plus_deductions_equals_gross(self):
        for p in ("ON", "BC", "AB", "QC"):
            r = calculate_canadian_payroll(95_000.0, p)
            self.assertAlmostEqual(r["net_annual"] + r["total_deductions"], 95_000.0, places=1)

    def test_unsupported_province_raises(self):
        with self.assertRaises(ValueError):
            calculate_canadian_payroll(80_000.0, "ZZ")

    def test_negative_salary_raises(self):
        with self.assertRaises(ValueError):
            calculate_canadian_payroll(-1000.0, "ON")

    def test_html_report_renders_all_four_provinces(self):
        html = render_html_report(compare_provinces(110_000.0))
        self.assertIn("<svg", html)
        for p in ("ON", "BC", "AB", "QC"):
            self.assertIn(p, html)


if __name__ == "__main__":
    unittest.main()
