import typer
import sqlite3
from pathlib import Path
from rich.console import Console
from rich.table import Table

import config
from quarantine import init_db
from scanner import scan_directory

app = typer.Typer(help="NSFW Content Isolator: Scan for explicit media safely and securely.")
console = Console()

@app.command()
def scan(
    directory: str = typer.Argument(..., help="Path to the directory to scan"),
    dry_run: bool = typer.Option(True, "--dry-run/--execute", help="If True, only logs instead of moving files.")
):
    """Scan a directory for explicit images and videos."""
    path = Path(directory).resolve()
    if not path.is_dir():
        console.print(f"[bold red]Error:[/bold red] '{directory}' is not a valid directory.")
        raise typer.Exit(code=1)
        
    # Update config dry-run state for this execution session
    config.DRY_RUN = dry_run
    
    # Ensure database exists
    init_db()
    
    console.print(f"[bold]Starting NSFW Scanner:[/bold]")
    console.print(f"[dim]Dry Run:[dim] {'Enabled (Safe)' if dry_run else 'Disabled (DANGER: Moving files)'}")
    
    scan_directory(path)

@app.command()
def history():
    """View the history of quarantined (vaulted) files."""
    if not config.DB_FILE.exists():
        console.print("[yellow]Vault database is empty. Haven't run a scan yet.[/yellow]")
        return
        
    conn = sqlite3.connect(str(config.DB_FILE))
    cursor = conn.cursor()
    cursor.execute("SELECT id, original_path, confidence, quarantined_at, is_video FROM vault ORDER BY quarantined_at DESC LIMIT 50")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        console.print("[yellow]No items currently strictly quarantined.[/yellow]")
        return
        
    table = Table(title="Vault History (Last 50 items)")
    table.add_column("Type", justify="center", style="cyan")
    table.add_column("Original Path", style="dim")
    table.add_column("Confidence", justify="right", style="green")
    table.add_column("Quarantined At", style="magenta")
    
    for row in rows:
        file_type = "Video" if row[4] else "Image"
        # Truncate long paths for the table view
        orig = row[1] if len(row[1]) < 60 else "..." + row[1][-57:]
        conf = f"{row[2] * 100:.1f}%"
        date = row[3][:16].replace("T", " ")
        table.add_row(file_type, orig, conf, date)
        
    console.print(table)


@app.command()
def vault():
    """Prints the actual directory where files are vaulted on the PC."""
    console.print(f"[bold red]Your offline Vault is stored at:[/bold red] {config.VAULT_DIR}")


if __name__ == "__main__":
    app()
