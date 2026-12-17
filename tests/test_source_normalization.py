import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_source_data import identify, parse_integer


class SourceNormalizationTests(unittest.TestCase):
    def test_parse_integer_accepts_plain_and_grouped_values(self):
        self.assertEqual(parse_integer("350000000"), 350000000)
        self.assertEqual(parse_integer("44,860,000"), 44860000)

    def test_parse_integer_rejects_invalid_values(self):
        for value in ("", "12.5", "abc", "-100"):
            with self.subTest(value=value):
                self.assertIsNone(parse_integer(value))

    def test_domain_aliases_match_without_literal_backslashes(self):
        cases = {
            "moneycontrol.com": ("Moneycontrol", "moneycontrol"),
            "cricbuzz.com": ("Cricbuzz", "cricbuzz"),
            "aajtak.in": ("Aaj Tak", "aaj_tak"),
            "jagran.com": ("Jagran", "jagran"),
            "eenadu.net": ("Eenadu", "eenadu"),
            "hindustantimes.com": ("Hindustan Times", "hindustan_times"),
            "livehindustan.com": ("Live Hindustan", "live_hindustan"),
            "newsbytesapp.com": ("NewsBytes", "newsbytes"),
            "navbharattimes.indiatimes.com": ("Navbharat Times", "navbharat_times"),
            "learncbse.in": ("LearnCBSE", "learncbse"),
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(identify(source), expected)

    def test_plus_brands_are_normalized(self):
        self.assertEqual(identify("JioTV+"), ("JioTV+", "jiotv_plus"))
        self.assertEqual(identify("Xiaomi TV+"), ("Xiaomi TV+", "xiaomi"))


if __name__ == "__main__":
    unittest.main()
