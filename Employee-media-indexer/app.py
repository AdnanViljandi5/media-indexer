import streamlit as st

from src.page_shell import initialize_standard_page
from src.service_registry import get_admin_service
from src.ui import render_note, render_section_header

initialize_standard_page(
    page_title="Employee Media Indexer Prototype",
    section_name="Overview",
    section_note="Local prototype workspace for privacy, compliance, and media review operations.",
    eyebrow="Workspace",
    title="Employee Media Indexer",
    description=(
        "Local operational workspace for capturing, linking, reviewing, and exporting "
        "employee-related media records."
    ),
)

counts = get_admin_service().get_counts()
metric_col_1, metric_col_2, metric_col_3 = st.columns(3)
metric_col_1.metric("Employees", counts["employees"])
metric_col_2.metric("Assets", counts["assets"])
metric_col_3.metric("Employee Asset Links", counts["asset_employee_links"])

content_col_1, content_col_2 = st.columns([1.15, 0.85], gap="large")

with content_col_1:
    with st.container(border=True):
        render_section_header(
            title="Work Areas",
            description=(
                "Open the main operational workflows directly from the landing page."
            ),
            kicker="Navigation",
        )
        link_col_1, link_col_2 = st.columns(2, gap="large")
        with link_col_1:
            st.page_link(
                "pages/Upload Asset.py",
                label="Upload Asset",
                use_container_width=True,
            )
            st.caption("Add new asset records and link them to one or more employees.")
            st.page_link(
                "pages/Search By Employee.py",
                label="Search By Employee",
                use_container_width=True,
            )
            st.caption("Review linked assets for an employee and export the result set.")
        with link_col_2:
            st.page_link(
                "pages/Asset Browser.py",
                label="Asset Browser",
                use_container_width=True,
            )
            st.caption("Scan the full library and narrow records with operational filters.")
            st.page_link(
                "pages/Admin View.py",
                label="Admin View",
                use_container_width=True,
            )
            st.caption("Inspect counts, distributions, and underlying prototype tables.")

    with st.container(border=True):
        render_section_header(
            title="Operational Notes",
            description=(
                "The current workspace is intentionally local and suited to review, validation, and internal discussion."
            ),
            kicker="Scope",
        )
        notes_col_1, notes_col_2 = st.columns(2, gap="large")
        with notes_col_1:
            st.markdown(
                "- Local SQLite database\n"
                "- Local filesystem storage\n"
                "- Seeded employee directory data\n"
                "- Streamlit multipage interface"
            )
        with notes_col_2:
            st.markdown(
                "- Employee-based asset linking\n"
                "- Grouped employee review results\n"
                "- CSV export for linked assets\n"
                "- Read-only admin inspection views"
            )

with content_col_2:
    with st.container(border=True):
        render_section_header(
            title="Prototype Snapshot",
            description=(
                "Current operating characteristics of the local prototype environment."
            ),
            kicker="Status",
        )
        snapshot_col_1, snapshot_col_2 = st.columns(2, gap="large")
        with snapshot_col_1:
            st.caption("Employee Source")
            st.write("Seeded local CSV and SQLite")
            st.caption("Media Classification")
            st.write("Automatic by file extension")
        with snapshot_col_2:
            st.caption("Asset Storage")
            st.write("Local uploads directory")
            st.caption("Export")
            st.write("Employee-linked CSV export")

    with st.container(border=True):
        render_section_header(
            title="Readiness",
            description=(
                "This environment is intended for internal review and workflow validation."
            ),
            kicker="Review Status",
        )
        render_note(
            "The current implementation preserves core workflow functionality while remaining lightweight enough for IT, privacy, and compliance review."
        )
        st.caption(
            "Typical flow: upload assets, search by employee for review, use the browser for library checks, and use admin view for data validation."
        )
