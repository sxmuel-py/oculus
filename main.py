import typer
import sqlite3
from pathlib import Path
from rich.console import Console
from rich.table import Table

import config
from quarantine import init_db
from scanner import scan_directory

app = typer.Typer(help="Oculus: Scan and isolate explicit media safely and securely.")
console = Console()

@app.command()
def scan(
    directory: str = typer.Argument(None, help="Path to the directory to scan. Leave blank for interactive prompt."),
    dry_run: bool = typer.Option(True, "--dry-run/--execute", help="If True, only logs instead of moving files.")
):
    """Scan a directory for explicit images and videos."""
    if directory is None:
        from rich.prompt import Prompt
        console.print("\n[bold cyan]Interactive Scan Mode[/bold cyan]")
        console.print("This tool will recursively scan a folder for images and videos.")
        example_path = Path.home() / "Downloads"
        directory = Prompt.ask(f"📁 [bold yellow]Enter the directory path to scan (e.g., {example_path})[/bold yellow]")
        
        if not directory or directory.strip().lower() in ['exit', 'quit']:
            console.print("[red]Operation cancelled.[/red]")
            return
            
        dry_run_input = Prompt.ask("🛡️  [bold yellow]Enable Dry-Run (safe mode)?[/bold yellow] [y/n]", default="y")
        dry_run = dry_run_input.lower().startswith('y')
        
    path = Path(directory).resolve()
    if not path.is_dir():
        console.print(f"[bold red]Error:[/bold red] '{directory}' is not a valid directory.")
        raise typer.Exit(code=1)
        
    # Update config dry-run state for this execution session
    config.DRY_RUN = dry_run
    
    # Ensure database exists
    init_db()
    
    console.print(f"[bold]Starting Oculus Scanner:[/bold]")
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
    table.add_column("ID", style="yellow")
    table.add_column("Type", justify="center", style="cyan")
    table.add_column("Original Path", style="dim")
    table.add_column("Confidence", justify="right", style="green")
    table.add_column("Quarantined At", style="magenta")
    
    for row in rows:
        file_id = row[0]
        file_type = "Video" if row[4] else "Image"
        # Truncate long paths for the table view
        orig = row[1] if len(row[1]) < 50 else "..." + row[1][-47:]
        conf = f"{row[2] * 100:.1f}%"
        date = row[3][:16].replace("T", " ")
        table.add_row(file_id[:8], file_type, orig, conf, date)
        
    console.print(table)
    console.print("\n[dim]To restore a file: ./run.sh restore <id>[/dim]")

@app.command()
def restore(file_id: str = typer.Argument(None, help="The ID (or first 8 chars) of the file to restore")):
    """Restore a file from the vault back to its original location."""
    if file_id is None:
        history()
        from rich.prompt import Prompt
        console.print("")
        file_id = Prompt.ask("↩️  [bold yellow]Enter the ID of the file to restore[/bold yellow]")
        if not file_id or file_id.strip().lower() in ['exit', 'quit']:
            console.print("[red]Operation cancelled.[/red]")
            return
    if not config.DB_FILE.exists():
        console.print("[yellow]Vault database is empty.[/yellow]")
        return
        
    conn = sqlite3.connect(str(config.DB_FILE))
    cursor = conn.cursor()
    # Support partial ID matching (like git hashes)
    cursor.execute("SELECT id, original_path, vault_path FROM vault WHERE id LIKE ?", (f"{file_id}%",))
    row = cursor.fetchone()
    
    if not row:
        console.print(f"[red]Error: No quarantined file found matching ID '{file_id}'[/red]")
        conn.close()
        return
        
    full_id, original_path, vault_path = row
    
    v_path = Path(vault_path)
    o_path = Path(original_path)
    
    if not v_path.exists():
        console.print(f"[red]Error: The file no longer exists in the vault at {vault_path}[/red]")
        # Optionally clean up the DB here
        conn.close()
        return
        
    try:
        import shutil
        import os
        
        # Ensure the destination directory still exists
        o_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Move it back
        shutil.move(str(v_path), str(o_path))
        
        # Remove from database
        cursor.execute("DELETE FROM vault WHERE id = ?", (full_id,))
        conn.commit()
        
        console.print(f"[bold green]Successfully restored![/bold green]")
        console.print(f"[dim]Moved back to: {original_path}[/dim]")
        
    except Exception as e:
        console.print(f"[bold red]Failed to restore file: {e}[/bold red]")
    finally:
        conn.close()


@app.command()
def vault():
    """Prints the actual directory where files are vaulted on the PC."""
    console.print(f"[bold red]Your offline Vault is stored at:[/bold red] {config.VAULT_DIR}")

@app.command("guide")
def guide():
    """Displays a rich, interactive help guide explaining features."""
    from rich.panel import Panel
    from rich.markdown import Markdown
    
    guide_text = """
# 👁️ Oculus Guide

Welcome to **Oculus**, a privacy-first, offline Computer Vision tool designed to protect your PC.
It uses advanced mathematical heuristics (OpenCV Skin-tone ratios and Haar Cascade Face Detection) to locate explicit imagery and video frames.

## ✨ Core Features

1. **Scan (Interactive & CLI):** Detects explicit media without downloading heavy AI models.
2. **Video Support:** Intelligently extracts keyframes from videos to catch explicit motion media.
3. **Secure Vault:** Physically relocates flagged files to a safe, hidden `Vault` directory.
4. **History & Restore:** Keeps a persistent SQLite record so you can view past scans and instantly restore false positives.
5. **Dry-Run Mode:** Safely test the scanner without modifying or moving any files.

## 💻 How to Use

- **Interactive Mode:** Just type `./run.sh scan` and hit Enter! The software will ask you for paths and options.
- **View History:** Type `./run.sh history` to see the vault database and IDs.
- **Restore a File:** Type `./run.sh restore` to interactively pick a file to revert.
- **Command Line Power-user:** `./run.sh scan /path/to/folder --execute`
    """
    console.print(Panel(Markdown(guide_text), title="[bold cyan]Oculus User Manual[/bold cyan]", border_style="cyan"))

@app.callback(invoke_without_command=True)
def main_callback(ctx: typer.Context):
    """Oculus: Scan and isolate explicit media safely and securely."""
    if ctx.invoked_subcommand is None:
        console.print("\n[bold cyan]👁️  Welcome to Oculus 👁️[/bold cyan]")
        console.print("[dim]Type [bold white]./run.sh --help[/bold white] to see commands, or [bold white]./run.sh guide[/bold white] for the user manual.[/dim]\n")
        console.print("To start an interactive scan immediately, run: [bold green]./run.sh scan[/bold green]\n")
if __name__ == "__main__":
    app()
