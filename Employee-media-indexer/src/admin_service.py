from src.db import get_connection


ALLOWED_TABLES = {"employees", "assets", "asset_employee_links"}


class AdminService:
    """Read-only helpers for inspecting prototype data."""

    def get_counts(self) -> dict[str, int]:
        with get_connection() as connection:
            return self._build_counts(connection)

    def get_summary_statistics(self) -> dict[str, object]:
        with get_connection() as connection:
            counts = self._build_counts(connection)
            assets_by_media_type = self._get_group_counts(
                connection,
                "assets",
                "media_type",
            )
            assets_by_platform = self._get_group_counts(
                connection,
                "assets",
                "platform",
            )
            assets_by_storage_provider = self._get_group_counts(
                connection,
                "assets",
                "storage_provider",
            )

        average_links_per_asset = 0.0
        if counts["assets"] > 0:
            average_links_per_asset = counts["asset_employee_links"] / counts["assets"]

        return {
            "counts": counts,
            "assets_by_media_type": assets_by_media_type,
            "assets_by_platform": assets_by_platform,
            "assets_by_storage_provider": assets_by_storage_provider,
            "average_links_per_asset": average_links_per_asset,
        }

    def get_table_rows(self, table_name: str) -> list[dict[str, object]]:
        if table_name not in ALLOWED_TABLES:
            raise ValueError(f"Unsupported table name: {table_name}")

        with get_connection() as connection:
            rows = connection.execute(
                f"SELECT * FROM {table_name} ORDER BY id"
            ).fetchall()

        return [dict(row) for row in rows]

    def _get_group_counts(
        self,
        connection,
        table_name: str,
        column_name: str,
    ) -> list[dict[str, object]]:
        rows = connection.execute(
            f"""
            SELECT
                COALESCE(NULLIF(TRIM({column_name}), ''), 'Not set') AS label,
                COUNT(*) AS count
            FROM {table_name}
            GROUP BY label
            ORDER BY count DESC, label
            """
        ).fetchall()

        return [dict(row) for row in rows]

    def _build_counts(self, connection) -> dict[str, int]:
        return {
            "employees": self._get_table_count(connection, "employees"),
            "assets": self._get_table_count(connection, "assets"),
            "asset_employee_links": self._get_table_count(
                connection,
                "asset_employee_links",
            ),
        }

    def _get_table_count(self, connection, table_name: str) -> int:
        return connection.execute(
            f"SELECT COUNT(*) AS count FROM {table_name}"
        ).fetchone()["count"]
