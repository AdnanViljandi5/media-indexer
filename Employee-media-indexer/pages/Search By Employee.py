import streamlit as st

from src.asset_review import (
    build_linked_asset_csv,
    group_linked_assets,
    summarize_linked_assets,
)
from src.page_shell import initialize_standard_page
from src.service_registry import get_asset_service, get_employee_service
from src.ui import (
    render_definition_grid,
    render_note,
    render_section_header,
)

initialize_standard_page(
    page_title="Search By Employee",
    section_name="Employee Review",
    section_note="Search employee records, review linked assets, and export results for follow-up.",
    eyebrow="Privacy Review",
    title="Search By Employee",
    description=(
        "Locate an employee by name or work email, review every linked asset grouped by "
        "platform and media type, and export the resulting inventory as a CSV file."
    ),
)

employee_service = get_employee_service()
asset_service = get_asset_service()

if "employee_review_search" not in st.session_state:
    st.session_state["employee_review_search"] = ""

with st.container(border=True):
    render_section_header(
        title="Employee Lookup",
        description=(
            "Search the prototype employee directory and select the record you want to review."
        ),
        kicker="Search",
    )

    search_col_1, search_col_2 = st.columns([1.3, 1], gap="large")
    with search_col_1:
        search_query = st.text_input(
            "Find Employee",
            placeholder="Search by full name or work email",
            key="employee_review_search",
            help="Search the prototype employee directory by name or work email.",
        )

    matching_employees = employee_service.search(search_query)

    selected_employee = None
    with search_col_2:
        if matching_employees:
            selected_employee = st.selectbox(
                "Choose Matching Employee",
                options=matching_employees,
                format_func=lambda employee: (
                    f"{employee.full_name} ({employee.work_email})"
                ),
                index=None if len(matching_employees) > 1 else 0,
                placeholder="Select a matching employee",
            )
        else:
            st.text_input(
                "Choose Matching Employee",
                value="Search to load matching employees",
                disabled=True,
            )

    if search_query.strip() and not matching_employees:
        render_note("No employees matched that search.")
    elif search_query.strip():
        st.caption(f"{len(matching_employees)} matching employee(s) found.")
        if len(matching_employees) > 1:
            st.caption("Select the correct employee from the list to review linked assets.")

if selected_employee and selected_employee.id is not None:
    linked_assets = asset_service.get_assets_for_employee(selected_employee.id)

    if not linked_assets:
        st.info("No linked assets were found for this employee.")
    else:
        summary = summarize_linked_assets(linked_assets)
        csv_export = build_linked_asset_csv(linked_assets)

        with st.container(border=True):
            render_section_header(
                title=selected_employee.full_name,
                description=(
                    f"{selected_employee.work_email} | {selected_employee.department}"
                ),
                kicker="Selected Employee",
            )

            metric_col_1, metric_col_2, metric_col_3, metric_col_4 = st.columns(4)
            metric_col_1.metric("Linked Assets", summary["asset_count"])
            metric_col_2.metric("Platforms", summary["platform_count"])
            metric_col_3.metric("Media Types", summary["media_type_count"])
            metric_col_4.metric("Storage Providers", summary["storage_provider_count"])

            safe_employee_name = selected_employee.full_name.lower().replace(" ", "_")
            st.download_button(
                "Download Linked Assets CSV",
                data=csv_export,
                file_name=f"{safe_employee_name}_linked_assets.csv",
                mime="text/csv",
                use_container_width=True,
                help="Export all linked assets currently shown for this employee.",
            )
            st.caption("Results are grouped by platform first, then by media type.")

        for platform_label, grouped_media_assets in group_linked_assets(linked_assets):
            platform_assets = [
                asset
                for _, media_assets in grouped_media_assets
                for asset in media_assets
            ]
            with st.container(border=True):
                render_section_header(
                    title=f"{platform_label} ({len(platform_assets)})",
                    description="Linked assets associated with this platform.",
                    kicker="Platform",
                )

                for media_type_label, media_assets in grouped_media_assets:
                    st.markdown(f"### Media Type: {media_type_label} ({len(media_assets)})")

                    for asset in media_assets:
                        with st.container(border=True):
                            render_section_header(
                                title=asset.file_name,
                                description=(
                                    f"Uploader: {asset.uploader or 'Not set'} | "
                                    f"Upload Date: {asset.upload_date or 'Not set'}"
                                ),
                                kicker="Asset Record",
                            )
                            render_definition_grid(
                                [
                                    ("File Name", asset.file_name),
                                    ("Media Type", asset.media_type or "Not set"),
                                    ("Platform", asset.platform or "Not set"),
                                    ("Source Label", asset.source_label or "Not set"),
                                    ("Uploader", asset.uploader or "Not set"),
                                    ("Upload Date", asset.upload_date or "Not set"),
                                    ("Notes", asset.notes or "Not set"),
                                    (
                                        "Storage Provider",
                                        asset.storage_provider or "Not set",
                                    ),
                                    ("Storage Path", asset.storage_path or "Not set"),
                                    ("Web URL", asset.web_url or "Not set"),
                                ]
                            )
