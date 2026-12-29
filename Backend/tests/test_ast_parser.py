import tempfile
import unittest
from pathlib import Path

from vericore.ast_parser import parse_python_file


class TestASTParser(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_path = Path(self.temp_dir.name) / "sample.py"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_extracts_imports(self):
        self.file_path.write_text(
            "import os\nfrom pathlib import Path\n",
            encoding="utf-8",
        )
        result = parse_python_file(self.file_path)
        self.assertEqual(len(result.imports), 2)
        self.assertEqual(result.imports[0].names, ["os"])
        self.assertEqual(result.imports[1].module, "pathlib")

    def test_extracts_class_and_method(self):
        self.file_path.write_text(
            "class UserService:\n"
            "    def create_user(self, name: str) -> bool:\n"
            "        return True\n",
            encoding="utf-8",
        )
        result = parse_python_file(self.file_path)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0].name, "UserService")
        self.assertEqual(len(result.functions), 1)
        self.assertEqual(
            result.functions[0].qualified_name,
            "UserService.create_user",
        )
        self.assertEqual(result.functions[0].return_annotation, "bool")

    def test_extracts_async_function(self):
        self.file_path.write_text(
            "async def fetch_data(url: str) -> dict:\n"
            "    return {}\n",
            encoding="utf-8",
        )
        result = parse_python_file(self.file_path)
        self.assertEqual(len(result.functions), 1)
        self.assertTrue(result.functions[0].is_async)

    def test_handles_syntax_error(self):
        self.file_path.write_text(
            "def broken(:\n    pass\n",
            encoding="utf-8",
        )
        result = parse_python_file(self.file_path)
        self.assertIsNotNone(result.syntax_error)
        self.assertEqual(result.error_line, 1)
        self.assertEqual(len(result.functions), 0)

    def test_extracts_parameter_details(self):
        self.file_path.write_text(
            "def example(a: int, b=10, *, c: str = 'x'):\n"
            "    pass\n",
            encoding="utf-8",
        )
        result = parse_python_file(self.file_path)
        parameters = result.functions[0].parameters
        self.assertEqual(len(parameters), 3)
        self.assertEqual(parameters[0].annotation, "int")
        self.assertFalse(parameters[0].has_default)
        self.assertTrue(parameters[1].has_default)
        self.assertEqual(parameters[2].kind, "keyword_only")


if __name__ == "__main__":
    unittest.main()
