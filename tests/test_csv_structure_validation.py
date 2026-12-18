import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


class CsvStructureValidationTests(unittest.TestCase):
    def test_builder_input_csvs_have_headers_and_consistent_rows(self):
        paths = [
            DATA / "source_inventory.csv",
            DATA / "normalized_inventory.csv",
            DATA / "phase2_inventory_review.csv",
            DATA / "audience_evidence_register.csv",
            DATA / "final_decision_register.csv",
        ]
        for path in paths:
            with self.subTest(file=path.name):
                with path.open(encoding="utf-8-sig", newline="") as handle:
                    reader = csv.reader(handle)
                    header = next(reader)
                    self.assertTrue(header)
                    self.assertEqual(len(header), len(set(header)))
                    for row_number, row in enumerate(reader, start=2):
                        self.assertEqual(
                            len(row), len(header),
                            f"{path.name}: row {row_number} has {len(row)} columns; expected {len(header)}",
                        )


if __name__ == "__main__":
    unittest.main()
