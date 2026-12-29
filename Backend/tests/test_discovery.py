import tempfile
import unittest
from pathlib import Path

from vericore.discovery import discover_files


class TestRepositoryDiscovery(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_discovers_nested_files(self):
        (self.root / "main.py").touch()
        nested = self.root / "src"
        nested.mkdir()
        (nested / "app.py").touch()

        result = discover_files(self.root)

        relative_paths = {
            path.relative_to(self.root).as_posix()
            for path in result
        }

        self.assertEqual(relative_paths, {"main.py", "src/app.py"})

    def test_skips_excluded_directories(self):
        (self.root / "main.py").touch()
        excluded = self.root / ".venv"
        excluded.mkdir()
        (excluded / "ignored.py").touch()

        result = discover_files(self.root)

        self.assertEqual([path.name for path in result], ["main.py"])

    def test_missing_path_raises_error(self):
        with self.assertRaises(FileNotFoundError):
            discover_files(self.root / "missing")

    def test_file_path_raises_error(self):
        file_path = self.root / "example.py"
        file_path.touch()

        with self.assertRaises(NotADirectoryError):
            discover_files(file_path)


if __name__ == "__main__":
    unittest.main()
