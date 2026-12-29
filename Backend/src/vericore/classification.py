
import hashlib
from dataclasses import dataclass
from pathlib import Path


CHUNK_SIZE = 1024 * 1024  # 1 MB
BINARY_CHECK_SIZE = 8192

SOURCE_EXTENSIONS = {
    ".py", ".pyi", ".js", ".jsx", ".ts", ".tsx",
    ".java", ".c", ".h", ".cpp", ".hpp", ".cs",
    ".go", ".rs", ".rb", ".php", ".swift", ".kt",
    ".scala", ".sql", ".sh", ".bash", ".ps1",
    ".html", ".css", ".scss", ".vue", ".svelte",
}

CONFIG_EXTENSIONS = {
    ".json", ".yaml", ".yml", ".toml", ".ini",
    ".cfg", ".conf", ".xml", ".properties",
    ".env", ".lock",
}

DOCUMENTATION_EXTENSIONS = {
    ".md", ".rst", ".txt", ".adoc",
}

MANIFEST_NAMES = {
    "dockerfile",
    "makefile",
    "justfile",
    "procfile",
    "gemfile",
    "rakefile",
}

SENSITIVE_NAMES = {
    ".env",
    ".env.local",
    ".env.production",
    "id_rsa",
    "id_ed25519",
    "credentials",
    "secrets",
}

SENSITIVE_EXTENSIONS = {
    ".pem", ".key", ".p12", ".pfx",
}


@dataclass(frozen=True)
class FileMetadata:
    relative_path: str
    extension: str
    category: str
    size_bytes: int
    sha256: str
    is_binary: bool
    security_scan_eligible: bool
    rag_eligible: bool


class FileChangedError(OSError):
    """Raised when a file changes during metadata extraction."""


def _calculate_sha256(file_path: Path) -> str:
    hasher = hashlib.sha256()

    with file_path.open("rb") as file:
        while chunk := file.read(CHUNK_SIZE):
            hasher.update(chunk)

    return hasher.hexdigest()


def _is_binary(file_path: Path) -> bool:
    with file_path.open("rb") as file:
        sample = file.read(BINARY_CHECK_SIZE)

    return b"\x00" in sample


def _classify_category(file_path: Path) -> str:
    extension = file_path.suffix.lower()
    filename = file_path.name.lower()

    if filename in MANIFEST_NAMES:
        return "manifest"

    if extension in SOURCE_EXTENSIONS:
        return "source_code"

    if extension in CONFIG_EXTENSIONS:
        return "configuration"

    if extension in DOCUMENTATION_EXTENSIONS:
        return "documentation"

    return "other"


def _is_sensitive_file(file_path: Path) -> bool:
    filename = file_path.name.lower()

    return (
        filename in SENSITIVE_NAMES
        or filename.startswith(".env.")
        or file_path.suffix.lower() in SENSITIVE_EXTENSIONS
    )



def classify_file(file_path: str | Path, repository_root: str | Path) -> FileMetadata:
    original_path = Path(file_path).expanduser()

    if original_path.is_symlink():
        raise ValueError("Symbolic links are not supported")

    root = Path(repository_root).expanduser().resolve()

    if not root.is_dir():
        raise NotADirectoryError(f"Invalid repository root: {root}")

    path = original_path.resolve(strict=True)

    if not path.is_file():
        raise FileNotFoundError(f"File does not exist: {path}")

    try:
        relative_path = path.relative_to(root).as_posix()
    except ValueError as exc:
        raise ValueError("File must be inside the repository root") from exc

    before = path.stat()

    is_binary = _is_binary(path)
    sha256 = _calculate_sha256(path)

    after = path.stat()

    if (
        before.st_size != after.st_size
        or before.st_mtime_ns != after.st_mtime_ns
    ):
        raise FileChangedError(
            f"File changed during processing: {relative_path}"
        )

    category = _classify_category(path)
    sensitive = _is_sensitive_file(path)

    return FileMetadata(
        relative_path=relative_path,
        extension=path.suffix.lower(),
        category=category,
        size_bytes=after.st_size,
        sha256=sha256,
        is_binary=is_binary,
        security_scan_eligible=True,
        rag_eligible=not is_binary and not sensitive,
    )

