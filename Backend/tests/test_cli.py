import tempfile
import unittest
from pathlib import Path

from rich.console import Console
from typer.testing import CliRunner

from vericore import cli
from vericore.cli import app


class TestCLI(unittest.TestCase):

    def setUp(self):
        self.runner = CliRunner()

        cli.console = Console(
            force_terminal=False,
            color_system=None,
            no_color=True,
        )

        self.temp_dir = tempfile.TemporaryDirectory()
        self.repo_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_valid_repository(self):
        (self.repo_path / "main.py").write_text(
            "def hello():\n    return 'hello'\n",
            encoding="utf-8",
        )

        result = self.runner.invoke(app, ["scan", str(self.repo_path)])

        self.assertEqual(result.exit_code, 0)
        self.assertIn("Vericore Repository Inventory", result.output)
        self.assertIn("Discovered files: 1", result.output)

    def test_invalid_repository_path(self):
        invalid_path = self.repo_path / "does_not_exist"

        result = self.runner.invoke(app, ["scan", str(invalid_path)])

        self.assertNotEqual(result.exit_code, 0)

    def test_empty_repository(self):
        result = self.runner.invoke(app, ["scan", str(self.repo_path)])

        self.assertEqual(result.exit_code, 0)
        self.assertIn("Discovered files: 0", result.output)
        self.assertIn("Syntax errors: 0", result.output)

    def test_python_syntax_error(self):
        (self.repo_path / "broken.py").write_text(
            "def broken(:\n    pass\n",
            encoding="utf-8",
        )

        result = self.runner.invoke(app, ["scan", str(self.repo_path)])

        self.assertEqual(result.exit_code, 0)
        self.assertIn("Syntax errors: 1", result.output)


if __name__ == "__main__":
    unittest.main()
