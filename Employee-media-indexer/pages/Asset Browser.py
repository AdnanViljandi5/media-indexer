import streamlit as st

from src.page_shell import initialize_standard_page
from src.service_registry import get_asset_service
from src.ui import render_section_header

initialize_standard_page(
    page_title="Asset Browser",
    section_name="Asset Browser",
    section_note="Review the full asset library and narrow results with practical operational filters.",
    eyebrow="Library Review",
    title="Asset Browser",
    description=(
        "Review all stored asset records in one place and apply focused filters for media type, "
        "platform, uploader, and storage provider."
    ),
)

asset_service = get_asset_service()
filter_options = asset_service.get_filter_options()

if "browser_media_type" not in st.session_state:
    st.session_state["browser_media_type"] = "All"
if "browser_platform" not in st.session_state:
    st.session_state["browser_platform"] = "All"
if "browser_uploader" not in st.session_state:
    st.session_state["browser_uploader"] = "All"
if "browser_storage_provider" not in st.session_state:
    st.session_state["browser_storage_provider"] = "All"

with st.container(border=True):
    render_section_header(
        title="Filters",
        description=(
            "Use the most relevant operational filters to narrow the current library view."
        ),
        kicker="Controls",
    )

    filter_row, reset_col = st.columns([6, 1], gap="large")
    with reset_col:
        if st.button("Reset Filters", use_container_width=True):
            st.session_state["browser_media_type"] = "All"
            st.session_state["browser_platform"] = "All"
            st.session_state["browser_uploader"] = "All"
            st.session_state["browser_storage_provider"] = "All"
            st.rerun()

    filter_col_1, filter_col_2, filter_col_3, filter_col_4 = filter_row.columns(4)

    with filter_col_1:
        selected_media_type = st.selectbox(
            "Media Type",
            options=["All", *filter_options["media_type"]],
            help="Filter the library by the stored media classification.",
            key="browser_media_type",
        )
    with filter_col_2:
        selected_platform = st.selectbox(
            "Source Platform",
            options=["All", *filter_options["platform"]],
            help="Filter by the recorded source platform.",
            key="browser_platform",
        )
    with filter_col_3:
        selected_uploader = st.selectbox(
            "Uploaded By",
            options=["All", *filter_options["uploader"]],
            help="Filter by the person or team that created the upload batch.",
            key="browser_uploader",
        )
    with filter_col_4:
        selected_storage_provider = st.selectbox(
            "Storage Provider",
            options=["All", *filter_options["storage_provider"]],
            help="Filter by where the asset file is stored.",
            key="browser_storage_provider",
        )

assets = asset_service.list_assets(
    media_type=None if selected_media_type == "All" else selected_media_type,
    platform=None if selected_platform == "All" else selected_platform,
    uploader=None if selected_uploader == "All" else selected_uploader,
    storage_provider=(
        None if selected_storage_provider == "All" else selected_storage_provider
    ),
)

platform_count = len({asset.platform or "Not set" for asset in assets})
uploader_count = len({asset.uploader or "Not set" for asset in assets})
storage_count = len({asset.storage_provider or "Not set" for asset in assets})

metric_col_1, metric_col_2, metric_col_3, metric_col_4 = st.columns(4)
metric_col_1.metric("Matching Assets", len(assets))
metric_col_2.metric("Platforms", platform_count)
metric_col_3.metric("Uploaders", uploader_count)
metric_col_4.metric("Storage Providers", storage_count)

active_filters = []
if selected_media_type != "All":
    active_filters.append(f"Media Type: {selected_media_type}")
if selected_platform != "All":
    active_filters.append(f"Source Platform: {selected_platform}")
if selected_uploader != "All":
    active_filters.append(f"Uploaded By: {selected_uploader}")
if selected_storage_provider != "All":
    active_filters.append(f"Storage Provider: {selected_storage_provider}")

with st.container(border=True):
    render_section_header(
        title="Asset Results",
        description=f"{len(assets)} asset(s) match the current filter set.",
        kicker="Review",
    )
    if active_filters:
        st.caption("Active filters: " + " | ".join(active_filters))

    if not assets:
        st.info("No assets matched the current filters. Reset filters or broaden one of the selections.")
    else:
        st.dataframe(
            [
                {
                    "ID": asset.id,
                    "File Name": asset.file_name,
                    "Media Type": asset.media_type or "Not set",
                    "Source Platform": asset.platform or "Not set",
                    "Source Label": asset.source_label or "Not set",
                    "Uploaded By": asset.uploader or "Not set",
                    "Upload Date": asset.upload_date or "Not set",
                    "Storage Provider": asset.storage_provider or "Not set",
                    "Storage Path": asset.storage_path or "Not set",
                }
                for asset in assets
            ],
            use_container_width=True,
            hide_index=True,
        )
