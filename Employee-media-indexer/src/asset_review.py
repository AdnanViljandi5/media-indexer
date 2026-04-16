from collections import defaultdict
import csv
from io import StringIO

from src.asset_service import LinkedAsset


LINKED_ASSET_EXPORT_FIELDS = [
    "file_name",
    "media_type",
    "platform",
    "source_label",
    "uploader",
    "upload_date",
    "notes",
    "storage_provider",
    "storage_path",
    "web_url",
]


def build_linked_asset_csv(linked_assets: list[LinkedAsset]) -> str:
    """Return a CSV export for the linked asset records shown in the UI."""
    csv_buffer = StringIO()
    csv_writer = csv.DictWriter(
        csv_buffer,
        fieldnames=LINKED_ASSET_EXPORT_FIELDS,
    )
    csv_writer.writeheader()

    for asset in linked_assets:
        csv_writer.writerow(build_linked_asset_export_row(asset))

    return csv_buffer.getvalue()


def build_linked_asset_export_row(asset: LinkedAsset) -> dict[str, str]:
    return {
        "file_name": asset.file_name,
        "media_type": asset.media_type or "",
        "platform": asset.platform or "",
        "source_label": asset.source_label or "",
        "uploader": asset.uploader or "",
        "upload_date": asset.upload_date or "",
        "notes": asset.notes or "",
        "storage_provider": asset.storage_provider or "",
        "storage_path": asset.storage_path or "",
        "web_url": asset.web_url or "",
    }


def summarize_linked_assets(linked_assets: list[LinkedAsset]) -> dict[str, int]:
    return {
        "asset_count": len(linked_assets),
        "platform_count": len({asset.platform or "Not set" for asset in linked_assets}),
        "media_type_count": len(
            {asset.media_type or "Not set" for asset in linked_assets}
        ),
        "storage_provider_count": len(
            {asset.storage_provider or "Not set" for asset in linked_assets}
        ),
    }


def group_linked_assets(
    linked_assets: list[LinkedAsset],
) -> list[tuple[str, list[tuple[str, list[LinkedAsset]]]]]:
    grouped_assets: dict[str, dict[str, list[LinkedAsset]]] = defaultdict(
        lambda: defaultdict(list)
    )

    for asset in linked_assets:
        platform_label = asset.platform or "Not set"
        media_type_label = asset.media_type or "Not set"
        grouped_assets[platform_label][media_type_label].append(asset)

    return [
        (
            platform_label,
            [
                (media_type_label, grouped_assets[platform_label][media_type_label])
                for media_type_label in sorted(grouped_assets[platform_label])
            ],
        )
        for platform_label in sorted(grouped_assets)
    ]
