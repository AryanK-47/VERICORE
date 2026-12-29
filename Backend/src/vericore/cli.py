from collections import Counter
from importlib.metadata import version
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from vericore.ast_parser import parse_python_file
from vericore.classification import classify_file
from vericore.discovery import discover_files


app = typer.Typer(
    name="vericore",
    help="Vericore - Codebase Security, Backed by Evidence.",
    no_args_is_help=True,
)

console = Console()


@app.command()
def version_info():
    """Display Vericore version."""
    console.print(
        f"[bold green]Vericore[/bold green] v{version('vericore-backend')}"
    )


@app.command()
def scan(
    repository_path: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=False,
        dir_okay=True,
        readable=True,
        resolve_path=True,
        help="Path to the repository.",
    ),
):
    """Inventory repository files and extract Python code structure."""

    try:
        files = discover_files(repository_path)
    except (OSError, ValueError) as error:
        console.print(f"[red]Discovery failed:[/red] {error}")
        raise typer.Exit(code=1)

    categories = Counter()
    binary_files = 0
    python_files = 0
    classes = 0
    functions = 0
    imports = 0
    syntax_errors = 0
    processing_errors = 0

    for file_path in files:
        try:
            metadata = classify_file(file_path, repository_path)
        except (OSError, ValueError) as error:
            processing_errors += 1
            console.print(
                f"[yellow]Could not classify {file_path}: {error}[/yellow]"
            )
            continue

        categories[metadata.category] += 1

        if metadata.is_binary:
            binary_files += 1

        if metadata.extension in {".py", ".pyi"} and not metadata.is_binary:
            try:
                result = parse_python_file(file_path)
                python_files += 1

                if result.syntax_error:
                    syntax_errors += 1
                else:
                    classes += len(result.classes)
                    functions += len(result.functions)
                    imports += len(result.imports)

            except (OSError, UnicodeError, RecursionError) as error:
                processing_errors += 1
                console.print(
                    f"[yellow]Could not parse {file_path}: {error}[/yellow]"
                )

    console.print()
    console.print("[bold green]Vericore Repository Inventory[/bold green]")
    console.print(f"Repository: {repository_path}")
    console.print(f"Discovered files: {len(files)}")

    table = Table(title="File Categories")
    table.add_column("Category", style="cyan")
    table.add_column("Files", justify="right")

    for category, count in sorted(categories.items()):
        table.add_row(category, str(count))

    console.print(table)

    console.print("\n[bold]Python AST Analysis[/bold]")
    console.print(f"Python files parsed: {python_files}")
    console.print(f"Classes: {classes}")
    console.print(f"Functions: {functions}")
    console.print(f"Imports: {imports}")
    console.print(f"Syntax errors: {syntax_errors}")

    console.print("\n[bold]Other Metrics[/bold]")
    console.print(f"Binary files: {binary_files}")
    console.print(f"Processing errors: {processing_errors}")

    console.print(
        "\n[dim]Note: This is repository inventory, not a security scan.[/dim]"
    )


@app.command()
def index():
    """Index a repository for code intelligence."""
    console.print("[yellow]Repository indexing is not implemented yet.[/yellow]")


@app.command()
def status():
    """Display Vericore system status."""
    console.print("[yellow]System status is not implemented yet.[/yellow]")


if __name__ == "__main__":
    app()
