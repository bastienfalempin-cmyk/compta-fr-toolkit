import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from compta_fr import depreciation, cash_flow, working_capital, margin_rate, check_fec

HEADER = "JournalCode|EcritureNum|EcritureDate|CompteNum|Debit|Credit\n"

class FinanceTests(unittest.TestCase):
    def test_schedule(self):
        plan = depreciation("1000", 3, 100)
        self.assertEqual(len(plan), 3)
        self.assertEqual(plan[-1].closing_net, Decimal("100.00"))
        self.assertEqual(sum(r.charge for r in plan), Decimal("900.00"))
    def test_rounding(self):
        self.assertEqual([r.charge for r in depreciation(100, 3)], list(map(Decimal, ["33.33","33.33","33.34"])))
    def test_pennies(self):
        self.assertEqual(depreciation("0.03", 5)[-1].closing_net, 0)
    def test_invalid(self):
        for args in [(100,0),(100,2,101),(-100,2),(100,True),("NaN",2),(1.2,2)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                depreciation(*args)
    def test_bfr(self):
        self.assertEqual(working_capital(10000, 8000, 12000), Decimal("6000.00"))
    def test_cash_flow(self):
        self.assertEqual(cash_flow(20000, 5000, 8000), Decimal("17000.00"))
    def test_margin(self):
        self.assertEqual(margin_rate(30, 200), Decimal("15.00"))
        with self.assertRaises(ValueError):
            margin_rate(0,0)

class FecTests(unittest.TestCase):
    def check(self, data):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "fec.txt"
            p.write_text(data, encoding="utf-8")
            return check_fec(p, delimiter="|")
    def test_balanced(self):
        data = HEADER+"AC|1|20260101|607|100,00|0\nAC|1|20260101|401|0|100.00\n"
        self.assertEqual(self.check(data), [])
    def test_journal_keys(self):
        data = HEADER+"AC|1|20260101|607|100|0\nVE|1|20260101|707|0|100\n"
        self.assertEqual([i.code for i in self.check(data)], ["unbalanced","unbalanced"])
    def test_invalid(self):
        data = HEADER+"AC|1|20260230|607|NaN|0\n"
        self.assertEqual([i.code for i in self.check(data)], ["date","amount"])
    def test_header(self):
        self.assertEqual(self.check("foo|bar\n")[0].code, "header")
    def test_empty(self):
        self.assertEqual(self.check(HEADER)[0].code, "empty")
    def test_wrong_width(self):
        self.assertIn("width", [i.code for i in self.check(HEADER+"AC|1\n")])
    def test_missing_identifier(self):
        self.assertEqual(self.check(HEADER+"|1|20260101|607|0|0\n")[0].code, "missing-value")

if __name__ == "__main__":
    unittest.main()
