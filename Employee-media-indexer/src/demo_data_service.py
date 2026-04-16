from dataclasses import dataclass
import csv
from functools import lru_cache
from pathlib import Path
import re
import sqlite3

from src.db import BASE_DIR, get_connection
from src.media_classifier import classify_media_type


ASSET_SEED_FILE_PATH = BASE_DIR / "data" / "assets_seed.csv"
DEMO_UPLOADS_DIR = BASE_DIR / "uploads" / "demo_assets"


@dataclass(frozen=True)
class DemoAssetSeed:
    file_name: str
    platform: str
    source_label: str
    uploader: str
    upload_date: str
    notes: str
    linked_employee_emails: list[str]


class DemoDataService:
    """Seed realistic synthetic demo assets for local prototype use."""

    def __init__(self, asset_seed_file_path: Path = ASSET_SEED_FILE_PATH) -> None:
        self.asset_seed_file_path = asset_seed_file_path

    def ensure_demo_data(self) -> None:
        asset_seeds = self._load_asset_seeds()

        with get_connection() as connection:
            employee_ids_by_email = {
                row["work_email"]: row["id"]
                for row in connection.execute(
                    """
                    SELECT id, work_email
                    FROM employees
                    """
                ).fetchall()
            }

            for asset_seed in asset_seeds:
                demo_file_path = self._ensure_demo_file(asset_seed)
                asset_id = self._get_or_create_asset(
                    connection=connection,
                    asset_seed=asset_seed,
                    demo_file_path=demo_file_path,
                )
                linked_employee_ids = self._resolve_linked_employee_ids(
                    employee_ids_by_email=employee_ids_by_email,
                    asset_seed=asset_seed,
                )
                self._insert_asset_links(
                    connection=connection,
                    asset_id=asset_id,
                    linked_employee_ids=linked_employee_ids,
                )

    def _load_asset_seeds(self) -> list[DemoAssetSeed]:
        if not self.asset_seed_file_path.exists():
            raise FileNotFoundError(
                f"Asset seed file not found: {self.asset_seed_file_path}"
            )

        return list(
            _load_asset_seeds_from_csv(
                asset_seed_file_path=str(self.asset_seed_file_path),
                modified_time_ns=self.asset_seed_file_path.stat().st_mtime_ns,
            )
        )

    def _ensure_demo_file(self, asset_seed: DemoAssetSeed) -> Path:
        DEMO_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        demo_file_path = DEMO_UPLOADS_DIR / Path(asset_seed.file_name).name

        if not demo_file_path.exists():
            demo_file_path.write_text(
                self._build_demo_file_contents(asset_seed),
                encoding="utf-8",
            )

        return demo_file_path

    def _build_demo_file_contents(self, asset_seed: DemoAssetSeed) -> str:
        return (
            "Synthetic demo asset placeholder\n"
            f"file_name={asset_seed.file_name}\n"
            f"platform={asset_seed.platform}\n"
            f"source_label={asset_seed.source_label}\n"
            f"uploader={asset_seed.uploader}\n"
            f"upload_date={asset_seed.upload_date}\n"
            f"notes={asset_seed.notes}\n"
        )

    def _build_external_file_id(self, file_name: str) -> str:
        normalized_name = re.sub(r"[^a-z0-9]+", "-", file_name.lower()).strip("-")
        return f"demo-{normalized_name}"

    def _get_or_create_asset(
        self,
        connection: sqlite3.Connection,
        asset_seed: DemoAssetSeed,
        demo_file_path: Path,
    ) -> int:
        external_file_id = self._build_external_file_id(asset_seed.file_name)
        existing_asset = connection.execute(
            """
            SELECT id
            FROM assets
            WHERE external_file_id = ?
            """,
            (external_file_id,),
        ).fetchone()

        if existing_asset:
            return int(existing_asset["id"])

        cursor = connection.execute(
            """
            INSERT INTO assets (
                file_name,
                file_path,
                media_type,
                platform,
                source_label,
                uploader,
                upload_date,
                notes,
                storage_provider,
                storage_path,
                external_file_id,
                web_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                asset_seed.file_name,
                str(demo_file_path),
                classify_media_type(asset_seed.file_name),
                asset_seed.platform,
                asset_seed.source_label,
                asset_seed.uploader,
                asset_seed.upload_date,
                asset_seed.notes,
                "local",
                str(demo_file_path),
                external_file_id,
                None,
            ),
        )
        return int(cursor.lastrowid)

    def _resolve_linked_employee_ids(
        self,
        employee_ids_by_email: dict[str, int],
        asset_seed: DemoAssetSeed,
    ) -> list[int]:
        return list(
            dict.fromkeys(
                employee_ids_by_email[email]
                for email in asset_seed.linked_employee_emails
                if email in employee_ids_by_email
            )
        )

    def _insert_asset_links(
        self,
        connection: sqlite3.Connection,
        asset_id: int,
        linked_employee_ids: list[int],
    ) -> None:
        if not linked_employee_ids:
            return

        connection.executemany(
            """
            INSERT OR IGNORE INTO asset_employee_links (asset_id, employee_id)
            VALUES (?, ?)
            """,
            [
                (asset_id, employee_id)
                for employee_id in linked_employee_ids
            ],
        )


@lru_cache(maxsize=4)
def _load_asset_seeds_from_csv(
    asset_seed_file_path: str,
    modified_time_ns: int,
) -> tuple[DemoAssetSeed, ...]:
    """Cache parsed demo asset seeds until the CSV file changes on disk."""
    del modified_time_ns

    path = Path(asset_seed_file_path)
    with path.open(
        mode="r",
        encoding="utf-8",
        newline="",
    ) as csv_file:
        reader = csv.DictReader(csv_file)
        return tuple(
            DemoAssetSeed(
                file_name=row["file_name"].strip(),
                platform=row["platform"].strip(),
                source_label=row["source_label"].strip(),
                uploader=row["uploader"].strip(),
                upload_date=row["upload_date"].strip(),
                notes=row["notes"].strip(),
                linked_employee_emails=[
                    email.strip().lower()
                    for email in row["linked_employee_emails"].split(";")
                    if email.strip()
                ],
            )
            for row in reader
            if row["file_name"].strip()
        )
