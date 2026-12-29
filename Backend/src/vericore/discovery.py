
import os
from pathlib import Path


EXCLUDED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
}


def discover_files(repository_path: str | Path) -> list[Path]:
    root = Path(repository_path).expanduser()

    if not root.exists():
        raise FileNotFoundError(f"Repository path does not exist: {root}")

    if not root.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {root}")

    root = root.resolve()
    discovered_files: list[Path] = []
    directories_to_visit = [root]

    while directories_to_visit:
        current_directory = directories_to_visit.pop()

        with os.scandir(current_directory) as entries:
            for entry in entries:
                entry_path = Path(entry.path)

                if entry.is_symlink():
                    continue

                if entry.is_dir(follow_symlinks=False):
                    if entry.name.casefold() not in EXCLUDED_DIRECTORIES:
                        directories_to_visit.append(entry_path)

                elif entry.is_file(follow_symlinks=False):
                    discovered_files.append(entry_path)

    return sorted(discovered_files)
