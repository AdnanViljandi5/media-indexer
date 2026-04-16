from pathlib import Path
import sqlite3


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "employee_media_indexer.db"


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection for the project database."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    return connection


def init_db() -> None:
    """Create the database and required tables if they do not already exist."""
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                work_email TEXT,
                department TEXT
            );

            CREATE TABLE IF NOT EXISTS assets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                media_type TEXT,
                platform TEXT,
                source_label TEXT,
                uploader TEXT,
                upload_date TEXT,
                notes TEXT,
                storage_provider TEXT,
                storage_path TEXT,
                external_file_id TEXT,
                web_url TEXT
            );

            CREATE TABLE IF NOT EXISTS asset_employee_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_id INTEGER NOT NULL,
                employee_id INTEGER NOT NULL,
                FOREIGN KEY (asset_id) REFERENCES assets (id) ON DELETE CASCADE,
                FOREIGN KEY (employee_id) REFERENCES employees (id) ON DELETE CASCADE,
                UNIQUE (asset_id, employee_id)
            );

            CREATE UNIQUE INDEX IF NOT EXISTS idx_employees_work_email
            ON employees (work_email);

            CREATE UNIQUE INDEX IF NOT EXISTS idx_assets_external_file_id
            ON assets (external_file_id)
            WHERE external_file_id IS NOT NULL;
            """
        )
