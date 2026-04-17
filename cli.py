import click
from rich.console import Console
from rich.table import Table
from src.core.engine import Engine
from src.utils.platform import get_platform

console = Console()


@click.group()
def cli():
    """🛡️ CleanCore by DemoSoft — System Privacy & Performance Tool"""
    pass


@cli.command()
def scan():
    """Scan system for issues."""
    engine = Engine(get_platform())
    results = engine.scan()
    table = Table(title="Scan Results", show_lines=True)
    table.add_column("Module", style="cyan")
    table.add_column("Issue", style="white")
    table.add_column("Status", style="bold")
    table.add_column("Impact", style="yellow")
    for module_name, items in results.items():
        for item in items:
            status = "🔴 Active" if item.status == "active" else "🟢 OK"
            table.add_row(module_name, item.name, status, item.impact)
    console.print(table)


@cli.command()
@click.option("--module", "-m", multiple=True, help="Module name(s) to fix")
@click.option("--dry-run", is_flag=True, help="Preview without applying")
def fix(module, dry_run):
    """Apply fixes."""
    engine = Engine(get_platform())
    results = engine.fix(list(module) or None, dry_run=dry_run)
    for mod, items in results.items():
        for r in items:
            icon = "✅" if r.success else "❌"
            console.print(f"{icon} [{mod}] {r.name}: {r.message}")


@cli.command()
@click.argument("snapshot", required=False)
def restore(snapshot):
    """Restore from a snapshot."""
    engine = Engine(get_platform())
    engine.restore(snapshot)
    console.print("✅ Restore complete.")


def run_cli(engine: Engine = None):
    cli()


if __name__ == "__main__":
    cli()
