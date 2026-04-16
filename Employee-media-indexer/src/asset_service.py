from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from src.db import get_connection
from src.media_classifier import classify_media_type
from src.storage_service import StorageService, StoredFileMetadata


@dataclass(frozen=True)
class AssetCreateInput:
    file_name: str
    platform: str
    source_label: str
    uploader: str
    notes: str


@dataclass(frozen=True)
class LinkedAsset:
    file_name: str
    media_type: str | None
    platform: str | None
    source_label: str | None
    uploader: str | None
    upload_date: str | None
    notes: str | None
    storage_provider: str | None
    storage_path: str | None
    web_url: str | None


@dataclass(frozen=True)
class AssetRecord:
    id: int
    file_name: str
    file_path: str
    media_type: str | None
    platform: str | None
    source_label: str | None
    uploader: str | None
    upload_date: str | None
    notes: str | None
    storage_provider: str | None
    storage_path: str | None
    external_file_id: str | None
    web_url: str | None


class AssetService:
    """Simple asset persistence layer for prototype use."""

    def __init__(self, storage_service: StorageService | None = None) -> None:
        self.storage_service = storage_service

    def create_asset(
        self,
        asset_input: AssetCreateInput,
        content: bytes,
        employee_ids: list[int] | None = None,
    ) -> int:
        storage_service = self._require_storage_service()
        stored_file = storage_service.save_file(
            file_name=asset_input.file_name,
            content=content,
        )

        upload_date = datetime.now(timezone.utc).isoformat()
        media_type = classify_media_type(asset_input.file_name)
        selected_employee_ids = self._deduplicate_employee_ids(employee_ids)

        try:
            with get_connection() as connection:
                asset_id = self._insert_asset_record(
                    connection=connection,
                    asset_input=asset_input,
                    stored_file=stored_file,
                    upload_date=upload_date,
                    media_type=media_type,
                )
                self._insert_employee_links(
                    connection=connection,
                    asset_id=asset_id,
                    employee_ids=selected_employee_ids,
                )

                return asset_id
        except Exception:
            self._delete_saved_file(stored_file.storage_path)
            raise

    def get_assets_for_employee(self, employee_id: int) -> list[LinkedAsset]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    assets.file_name,
                    assets.media_type,
                    assets.platform,
                    assets.source_label,
                    assets.uploader,
                    assets.upload_date,
                    assets.notes,
                    assets.storage_provider,
                    assets.storage_path,
                    assets.web_url
                FROM assets
                INNER JOIN asset_employee_links
                    ON asset_employee_links.asset_id = assets.id
                WHERE asset_employee_links.employee_id = ?
                ORDER BY assets.upload_date DESC, assets.file_name
                """,
                (employee_id,),
            ).fetchall()

        return [self._build_linked_asset(row) for row in rows]

    def list_assets(
        self,
        media_type: str | None = None,
        platform: str | None = None,
        uploader: str | None = None,
        storage_provider: str | None = None,
    ) -> list[AssetRecord]:
        query = """
            SELECT
                id,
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
            FROM assets
            WHERE 1 = 1
        """
        parameters: list[str] = []

        if media_type:
            query += " AND media_type = ?"
            parameters.append(media_type)
        if platform:
            query += " AND platform = ?"
            parameters.append(platform)
        if uploader:
            query += " AND uploader = ?"
            parameters.append(uploader)
        if storage_provider:
            query += " AND storage_provider = ?"
            parameters.append(storage_provider)

        query += " ORDER BY upload_date DESC, file_name"

        with get_connection() as connection:
            rows = connection.execute(query, parameters).fetchall()

        return [self._build_asset_record(row) for row in rows]

    def get_filter_options(self) -> dict[str, list[str]]:
        with get_connection() as connection:
            media_types = self._get_distinct_values(connection, "media_type")
            platforms = self._get_distinct_values(connection, "platform")
            uploaders = self._get_distinct_values(connection, "uploader")
            storage_providers = self._get_distinct_values(connection, "storage_provider")

        return {
            "media_type": media_types,
            "platform": platforms,
            "uploader": uploaders,
            "storage_provider": storage_providers,
        }

    def _get_distinct_values(self, connection, column_name: str) -> list[str]:
        rows = connection.execute(
            f"""
            SELECT DISTINCT {column_name}
            FROM assets
            WHERE {column_name} IS NOT NULL
              AND TRIM({column_name}) != ''
            ORDER BY {column_name}
            """
        ).fetchall()
        return [row[column_name] for row in rows]

    def _require_storage_service(self) -> StorageService:
        if self.storage_service is None:
            raise RuntimeError(
                "AssetService requires a storage service for create_asset operations."
            )
        return self.storage_service

    def _insert_asset_record(
        self,
        connection: sqlite3.Connection,
        asset_input: AssetCreateInput,
        stored_file: StoredFileMetadata,
        upload_date: str,
        media_type: str,
    ) -> int:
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
                asset_input.file_name,
                stored_file.file_path,
                media_type,
                asset_input.platform,
                asset_input.source_label,
                asset_input.uploader,
                upload_date,
                asset_input.notes,
                stored_file.storage_provider,
                stored_file.storage_path,
                stored_file.external_file_id,
                stored_file.web_url,
            ),
        )
        return int(cursor.lastrowid)

    def _insert_employee_links(
        self,
        connection: sqlite3.Connection,
        asset_id: int,
        employee_ids: list[int],
    ) -> None:
        if not employee_ids:
            return

        connection.executemany(
            """
            INSERT INTO asset_employee_links (asset_id, employee_id)
            VALUES (?, ?)
            """,
            [(asset_id, employee_id) for employee_id in employee_ids],
        )

    def _delete_saved_file(self, storage_path: str) -> None:
        saved_path = Path(storage_path)
        if saved_path.exists():
            saved_path.unlink()

    def _deduplicate_employee_ids(
        self,
        employee_ids: list[int] | None,
    ) -> list[int]:
        return list(dict.fromkeys(employee_ids or []))

    def _build_linked_asset(self, row) -> LinkedAsset:
        return LinkedAsset(
            file_name=row["file_name"],
            media_type=row["media_type"],
            platform=row["platform"],
            source_label=row["source_label"],
            uploader=row["uploader"],
            upload_date=row["upload_date"],
            notes=row["notes"],
            storage_provider=row["storage_provider"],
            storage_path=row["storage_path"],
            web_url=row["web_url"],
        )

    def _build_asset_record(self, row) -> AssetRecord:
        return AssetRecord(
            id=row["id"],
            file_name=row["file_name"],
            file_path=row["file_path"],
            media_type=row["media_type"],
            platform=row["platform"],
            source_label=row["source_label"],
            uploader=row["uploader"],
            upload_date=row["upload_date"],
            notes=row["notes"],
            storage_provider=row["storage_provider"],
            storage_path=row["storage_path"],
            external_file_id=row["external_file_id"],
            web_url=row["web_url"],
        )
