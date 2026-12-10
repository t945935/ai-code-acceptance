import codecs
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("import_orders.py")
HEADER = "order_id,quantity\n"


class ImportOrdersTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "input.csv"
        self.output = Path(directory.name) / "output.json"

    def run_import(self, contents):
        self.source.write_bytes(contents.encode("utf-8") if isinstance(contents, str) else contents)
        return subprocess.run(
            [sys.executable, SCRIPT, self.source, self.output],
            capture_output=True, text=True, encoding="utf-8", check=False,
        )

    def assert_rejected(self, contents, message):
        result = self.run_import(contents)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(message, result.stderr)
        self.assertFalse(self.output.exists())

    def test_valid_orders_keep_order_and_integer_quantity(self):
        data = codecs.BOM_UTF8 + b"order_id,quantity\r\n ORD-003 , 1 \r\nORD-001,999\r\n"
        result = self.run_import(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "Imported 2 orders")
        self.assertEqual(json.loads(self.output.read_text(encoding="utf-8")), [
            {"order_id": "ORD-003", "quantity": 1},
            {"order_id": "ORD-001", "quantity": 999},
        ])

    def test_duplicate_after_trim_rejects_entire_file(self):
        self.assert_rejected(HEADER + "ORD-001,4\n ORD-001 ,2\n", "record 3: duplicate")

    def test_invalid_quantity_rejects_entire_file(self):
        for index, quantity in enumerate(("0", "-1", "1000", "1.5", "01", "２", "")):
            with self.subTest(quantity=quantity):
                self.output = self.output.with_name(f"quantity-{index}.json")
                self.assert_rejected(HEADER + f"ORD-001,4\nORD-002,{quantity}\n", "record 3: quantity")

    def test_header_is_exact(self):
        self.assert_rejected("quantity,order_id\n1,ORD-001\n", "header")

    def test_header_only_is_rejected(self):
        self.assert_rejected(HEADER, "at least one")

    def test_invalid_order_id_is_rejected(self):
        self.assert_rejected(HEADER + "ord-001,1\n", "invalid order_id")

    def test_extra_column_is_rejected(self):
        self.assert_rejected(HEADER + "ORD-001,1,extra\n", "expected two fields")

    def test_malformed_quotes_are_rejected(self):
        self.assert_rejected(HEADER + 'ORD-001,"1\n', "Import failed")

    def test_invalid_utf8_is_rejected(self):
        self.assert_rejected(b"order_id,quantity\nORD-001,\xff\n", "Import failed")

    def test_existing_output_is_preserved(self):
        self.output.write_bytes(b"existing")
        result = self.run_import(HEADER + "ORD-001,1\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Import failed", result.stderr)
        self.assertEqual(self.output.read_bytes(), b"existing")


if __name__ == "__main__":
    unittest.main()
