import sqlite3
import shutil
import uuid
import datetime
from pathlib import Path
from rich.console import Console

from config import VAULT_DIR, APP_DIR, DRY_RUN

console = Console()
DB_FILE = APP_DIR / "vault.db"

def init_db():
    """Initializes the SQLite database used for tracking quarantined files."""
    conn = sqlite3.connect(str(DB_FILE))
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vault (
            id TEXT PRIMARY KEY,
            original_path TEXT NOT NULL,
            vault_path TEXT NOT NULL,
            confidence REAL NOT NULL,
            quarantined_at TIMESTAMP NOT NULL,
            is_video BOOLEAN NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def quarantine_file(original_path: str, confidence: float, is_video: bool = False):
    """
    Moves a flagged file into the vault and logs it in the database.
    If DRY_RUN is True, it only simulates the action.
    """
    orig_path = Path(original_path)
    
    if not orig_path.exists():
        console.print(f"[red]Error: Source file {orig_path} does not exist.[/red]")
        return
        
    unique_id = str(uuid.uuid4())
    # Create a unique filename in the vault to prevent collisions
    safe_filename = f"{unique_id}_{orig_path.name}"
    vault_dest = VAULT_DIR / safe_filename
    
    if DRY_RUN:
        console.print(f"[dim yellow][DRY RUN] Would quarantine:[/dim yellow] {orig_path} (Confidence: {confidence:.2f})")
        return
        
    try:
        # Move the file securely
        shutil.move(str(orig_path), str(vault_dest))
        
        # Log to database for easy restoration
        conn = sqlite3.connect(str(DB_FILE))
        cursor = conn.cursor()
        now = datetime.datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO vault (id, original_path, vault_path, confidence, quarantined_at, is_video)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (unique_id, str(orig_path), str(vault_dest), confidence, now, is_video))
        
        conn.commit()
        conn.close()
        
        console.print(f"[bold red]Quarantined:[/bold red] {orig_path} -> Vault (Confidence: {confidence:.2f})")
        
    except Exception as e:
        console.print(f"[bold red]Failed to quarantine {orig_path}: {e}[/bold red]")
