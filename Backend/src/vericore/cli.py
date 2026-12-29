import typer
from importlib.metadata import version
from rich.console import Console

app = typer.Typer(
    name="vericore",
    help="Vericore - Codebase Security, Backed by Evidence.",
    no_args_is_help=True,
)

console = Console()


@app.command()
def version_info():
    """Display Vericore version."""
    console.print(f"[bold green]Vericore[/bold green] v{version('vericore-backend')}")


@app.command()
def scan():
    """Scan a repository for security issues."""
    console.print("[yellow]Security scanning is not implemented yet.[/yellow]")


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