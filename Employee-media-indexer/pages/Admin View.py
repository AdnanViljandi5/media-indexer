import streamlit as st

from src.page_shell import initialize_standard_page
from src.service_registry import get_admin_service
from src.ui import render_note, render_section_header

initialize_standard_page(
    page_title="Admin View",
    section_name="Admin View",
    section_note="Inspect prototype counts, distributions, and raw tables for review and debugging.",
    eyebrow="Prototype Diagnostics",
    title="Admin View",
    description=(
        "Inspect the current prototype dataset, review simple summary statistics, and verify the "
        "underlying tables used by the application."
    ),
)

admin_service = get_admin_service()
summary = admin_service.get_summary_statistics()
counts = summary["counts"]

metric_col_1, metric_col_2, metric_col_3, metric_col_4 = st.columns(4)
metric_col_1.metric("Employees", counts["employees"])
metric_col_2.metric("Assets", counts["assets"])
metric_col_3.metric("Asset Links", counts["asset_employee_links"])
metric_col_4.metric(
    "Avg Links / Asset",
    f"{summary['average_links_per_asset']:.2f}",
)

with st.container(border=True):
    render_section_header(
        title="Summary Statistics",
        description=(
            "Use these distributions to review the current prototype dataset at a glance."
        ),
        kicker="Summary",
    )
    render_note(
        "This page is intended for prototype inspection and internal review. It exposes raw records for debugging and validation."
    )

    summary_col_1, summary_col_2, summary_col_3 = st.columns(3, gap="large")

    with summary_col_1:
        with st.container(border=True):
            render_section_header(
                title="Assets by Media Type",
                description="Distribution of stored assets by the current media classifier.",
                kicker="Breakdown",
            )
            st.dataframe(
                summary["assets_by_media_type"],
                use_container_width=True,
                hide_index=True,
            )

    with summary_col_2:
        with st.container(border=True):
            render_section_header(
                title="Assets by Platform",
                description="Operational distribution of assets across recorded source platforms.",
                kicker="Breakdown",
            )
            st.dataframe(
                summary["assets_by_platform"],
                use_container_width=True,
                hide_index=True,
            )

    with summary_col_3:
        with st.container(border=True):
            render_section_header(
                title="Assets by Storage Provider",
                description="Storage locations currently represented in the prototype dataset.",
                kicker="Breakdown",
            )
            st.dataframe(
                summary["assets_by_storage_provider"],
                use_container_width=True,
                hide_index=True,
            )

st.caption(
    "Use the tabs below to inspect the underlying prototype tables. Counts in each tab reflect the current dataset."
)

employee_tab, asset_tab, link_tab = st.tabs(
    [
        f"Employees ({counts['employees']})",
        f"Assets ({counts['assets']})",
        f"Asset Links ({counts['asset_employee_links']})",
    ]
)

with employee_tab:
    with st.container(border=True):
        render_section_header(
            title="Employees Table",
            description="Seeded employee records available to the prototype lookup flow.",
            kicker="Table Inspection",
        )
        st.caption(f"{counts['employees']} row(s)")
        st.dataframe(
            admin_service.get_table_rows("employees"),
            use_container_width=True,
            hide_index=True,
        )

with asset_tab:
    with st.container(border=True):
        render_section_header(
            title="Assets Table",
            description="Stored asset metadata, storage details, and upload context.",
            kicker="Table Inspection",
        )
        st.caption(f"{counts['assets']} row(s)")
        st.dataframe(
            admin_service.get_table_rows("assets"),
            use_container_width=True,
            hide_index=True,
        )

with link_tab:
    with st.container(border=True):
        render_section_header(
            title="Asset Employee Links Table",
            description="Join records connecting assets to one or more employees.",
            kicker="Table Inspection",
        )
        st.caption(f"{counts['asset_employee_links']} row(s)")
        st.dataframe(
            admin_service.get_table_rows("asset_employee_links"),
            use_container_width=True,
            hide_index=True,
        )
