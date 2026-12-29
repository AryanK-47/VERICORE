import hashlib
import tempfile
import unittest
from pathlib import Path

from vericore.classification import classify_file


class TestFileClassification(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_classifies_python_source(self):
        file_path = self.root / "main.py"
        file_path.write_text("print('hello')", encoding="utf-8")

        result = classify_file(file_path, self.root)

        self.assertEqual(result.category, "source_code")
        self.assertEqual(result.extension, ".py")
        self.assertFalse(result.is_binary)
        self.assertTrue(result.security_scan_eligible)
        self.assertTrue(result.rag_eligible)

    def test_calculates_correct_sha256(self):
        content = "Vericore security platform"
        file_path = self.root / "main.py"
        file_path.write_text(content, encoding="utf-8")

        result = classify_file(file_path, self.root)

        expected_hash = hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()

        self.assertEqual(result.sha256, expected_hash)

    def test_excludes_env_from_rag(self):
        file_path = self.root / ".env"
        file_path.write_text("API_KEY=secret", encoding="utf-8")

        result = classify_file(file_path, self.root)

        self.assertTrue(result.security_scan_eligible)
        self.assertFalse(result.rag_eligible)

    def test_detects_binary_file(self):
        file_path = self.root / "image.bin"
        file_path.write_bytes(b"\x00\x01\x02\x03")

        result = classify_file(file_path, self.root)

        self.assertTrue(result.is_binary)
        self.assertFalse(result.rag_eligible)

    def test_rejects_file_outside_repository(self):
        outside = self.root.parent / "outside.py"
        outside.write_text("print('outside')", encoding="utf-8")

        try:
            with self.assertRaises(ValueError):
                classify_file(outside, self.root)
        finally:
            outside.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
