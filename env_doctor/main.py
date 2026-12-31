import typer
import yaml
import os
from rich.console import Console
from rich.table import Table

from .checks import python_version, system_tools, dependencies, connections

app = typer.Typer(help="A CLI tool to diagnose the health of a development environment.")
console = Console()

def load_config(path: str):
    """Loads the configuration file."""
    if not os.path.exists(path):
        console.print(f"[bold red]Error:[/] Config file not found at [cyan]{path}[/].")
        raise typer.Exit(code=1)
    with open(path, 'r') as f:
        try:
            return yaml.safe_load(f)
        except yaml.YAMLError as e:
            console.print(f"[bold red]Error:[/] Could not parse YAML config file: {e}")
            raise typer.Exit(code=1)

@app.callback(invoke_without_command=True)
def main_callback(
    config_file: str = typer.Option(
        ".env-doctor.yml", 
        "--config", 
        "-c", 
        help="Path to the configuration file."
    )
):
    """
    Runs all configured health checks for the environment.
    """
    console.print("[bold green]🩺 Running Environment Doctor...[/]")
    
    config = load_config(config_file)
    if not isinstance(config, dict) or not config:
        console.print("[bold red]Error:[/] Config must be a non-empty mapping.")
        raise typer.Exit(code=1)

    # --- Result Table ---
    results_table = Table(title="[bold]Environment Health Check Report[/]")
    results_table.add_column("Check", justify="left", style="cyan", no_wrap=True)
    results_table.add_column("Details", justify="left")
    results_table.add_column("Status", justify="center")

    overall_success = True

    # --- Python Version Check ---
    if 'python_version' in config:
        success, message = python_version.check(config['python_version'])
        results_table.add_row("Python Version", message, "✅" if success else "❌")
        if not success: overall_success = False

    # --- System Tools Check ---
    if 'system_tools' in config:
        for tool_config in config['system_tools']:
            tool_name = tool_config.get("name")
            if not tool_name:
                continue

            is_required = tool_config.get("required", True)
            found, path = system_tools.check_tool(tool_name)

            if found:
                message = f"Found at [dim]{path}[/dim]"
                status = "✅"
                success = True
            else:
                if is_required:
                    message = "[bold red]Not found[/]"
                    status = "❌"
                    success = False
                    overall_success = False
                else:
                    message = "[yellow]Not found (optional)[/]"
                    status = "⚠️"
                    success = True # This check itself doesn't fail the build

            results_table.add_row(f"System Tool: [bold]{tool_name}[/]", message, status)
            
    # --- Dependencies Check ---
    if 'dependencies' in config:
        success, message = dependencies.check(config['dependencies'])
        results_table.add_row("Dependencies", message, "✅" if success else "❌")
        if not success: overall_success = False

    # --- Connections Check ---
    if 'connections' in config:
        results = connections.check(config['connections'])
        for label, success, detail in results:
            results_table.add_row(f"Connection: [bold]{label}[/]", detail, "✅" if success else "❌")
            if not success: overall_success = False

    if not results_table.row_count:
        console.print("[bold red]Error:[/] No checks ran.")
        raise typer.Exit(code=1)

    console.print(results_table)

    if not overall_success:
        console.print("\n[bold red]✖ Health check failed with one or more errors.[/]")
        raise typer.Exit(code=1)
    else:
        console.print("\n[bold green]✔ All health checks passed successfully![/]")


if __name__ == "__main__":
    app()
