import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_phase3 import read_csv, index_rows


class CsvStructureValidationTests(unittest.TestCase):
    def read_text(self, content):
        handle = tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8", delete=False)
        try:
            handle.write(content)
            handle.close()
            return read_csv(Path(handle.name))
        finally:
            Path(handle.name).unlink(missing_ok=True)

    def test_valid_quoted_commas_are_preserved(self):
        rows = self.read_text('name,notes\nPublisher,"ZEE5: Movies, TV Shows, Series"\n')
        self.assertEqual(rows[0]["notes"], "ZEE5: Movies, TV Shows, Series")

    def test_unquoted_extra_column_is_rejected(self):
        with self.assertRaisesRegex(SystemExit, "row 2 has 3 columns; expected 2"):
            self.read_text("name,notes\nPublisher,Movies,Series\n")

    def test_duplicate_headers_are_rejected(self):
        with self.assertRaisesRegex(SystemExit, "duplicate column names"):
            self.read_text("name,name\nA,B\n")

    def test_duplicate_source_row_keys_are_rejected(self):
        with self.assertRaisesRegex(SystemExit, "duplicate source_row_number=1"):
            index_rows([{"source_row_number": "1"}, {"source_row_number": "1"}],
                       "source_row_number", "test register")

    def test_blank_source_row_keys_are_rejected(self):
        with self.assertRaisesRegex(SystemExit, "blank source_row_number"):
            index_rows([{"source_row_number": ""}], "source_row_number", "test register")
    def test_empty_csv_is_rejected(self):
        with self.assertRaisesRegex(SystemExit, "CSV is empty"):
            self.read_text("")


if __name__ == "__main__":
    unittest.main()
