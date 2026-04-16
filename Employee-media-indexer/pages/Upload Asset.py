import streamlit as st

from src.asset_service import AssetCreateInput
from src.page_shell import initialize_standard_page
from src.service_registry import get_asset_service, get_employee_service
from src.ui import (
    render_definition_grid,
    render_note,
    render_section_header,
)

initialize_standard_page(
    page_title="Upload Asset",
    section_name="Asset Intake",
    section_note="Upload local files, capture source context, and link employee records.",
    eyebrow="Asset Intake",
    title="Upload Asset",
    description=(
        "Capture one or more files, record key source metadata, and associate every saved "
        "asset with the relevant employees in a single operational step."
    ),
)

UPLOAD_STATE_DEFAULTS = {
    "selected_employee_options": {},
    "upload_employee_search": "",
    "upload_selected_employee_ids": [],
    "upload_result": None,
}


def ensure_upload_state() -> None:
    for key, default_value in UPLOAD_STATE_DEFAULTS.items():
        if key not in st.session_state:
            if isinstance(default_value, dict):
                st.session_state[key] = default_value.copy()
            elif isinstance(default_value, list):
                st.session_state[key] = default_value.copy()
            else:
                st.session_state[key] = default_value


def clear_employee_selection() -> None:
    st.session_state["selected_employee_options"] = {}
    st.session_state["upload_selected_employee_ids"] = []
    st.session_state["upload_employee_search"] = ""


employee_service = get_employee_service()
ensure_upload_state()

if st.session_state["upload_result"]:
    result = st.session_state["upload_result"]
    with st.container(border=True):
        status_col_1, status_col_2 = st.columns([5, 1], gap="large")
        with status_col_1:
            render_section_header(
                title="Upload Complete",
                description=(
                    f"{result['file_count']} file(s) were saved successfully and recorded in the asset library."
                ),
                kicker="Status",
            )
        with status_col_2:
            if st.button("Dismiss", use_container_width=True):
                st.session_state["upload_result"] = None
                st.rerun()
        st.success("Assets saved successfully.")
        render_definition_grid(
            [
                ("Files Saved", str(result["file_count"])),
                ("Employees Linked", str(result["employee_count"])),
                ("Storage Provider", "local"),
                ("Media Type Handling", "Automatic by file extension"),
            ]
        )
        st.markdown("\n".join(f"- {file_name}" for file_name in result["saved_files"]))

layout_col_1, layout_col_2 = st.columns([1.25, 1], gap="large")

with layout_col_1:
    with st.container(border=True):
        render_section_header(
            title="Asset Details",
            description=(
                "Provide the files and the minimum metadata needed to save a clean asset record."
            ),
            kicker="Capture",
        )
        render_note(
            "Files are stored in the local prototype uploads folder. Media type is assigned "
            "automatically from the file extension at save time."
        )

        with st.form("upload_asset_form", clear_on_submit=True):
            uploaded_files = st.file_uploader(
                "Files to Upload",
                accept_multiple_files=True,
                help="Each selected file will be saved as a separate asset record.",
            )

            detail_col_1, detail_col_2 = st.columns(2, gap="large")
            with detail_col_1:
                platform = st.text_input(
                    "Source Platform",
                    placeholder="e.g. SharePoint, Teams, local archive",
                    help="Enter where the file originated or was collected from.",
                )
                uploader = st.text_input(
                    "Uploaded By",
                    placeholder="e.g. Privacy Operations or analyst name",
                    help="Record the team or person responsible for this upload batch.",
                )
            with detail_col_2:
                source_label = st.text_input(
                    "Source Label",
                    placeholder="e.g. DSAR intake, HR archive, investigation set",
                    help="Use a short reference label that will help users recognize the source later.",
                )
                notes = st.text_area(
                    "Notes",
                    height=168,
                    placeholder="Add any useful context for review, provenance, or follow-up.",
                    help="Optional operational context for future reviewers.",
                )

            submitted = st.form_submit_button(
                "Save Upload Batch",
                use_container_width=True,
            )
        if uploaded_files:
            st.caption(f"{len(uploaded_files)} file(s) currently selected for upload.")

with layout_col_2:
    with st.container(border=True):
        render_section_header(
            title="Employee Links",
            description=(
                "Search the prototype directory by name or work email, then select everyone "
                "who should be linked to this upload."
            ),
            kicker="Association",
        )

        employee_search_query = st.text_input(
            "Find Employees to Link",
            placeholder="Search by full name or work email",
            key="upload_employee_search",
            help="Search the prototype directory, then select all employees that should be linked to this upload.",
        )

        matching_employees = employee_service.search(employee_search_query)
        current_employee_labels = {
            employee.id: f"{employee.full_name} ({employee.work_email})"
            for employee in matching_employees
            if employee.id is not None
        }
        employee_labels = {
            **st.session_state["selected_employee_options"],
            **current_employee_labels,
        }

        if employee_search_query.strip() and not current_employee_labels:
            st.caption("No employees matched that search yet.")
        elif employee_search_query.strip():
            st.caption(f"{len(current_employee_labels)} matching employee(s) found.")

        selected_employee_ids = st.multiselect(
            "Selected Employees",
            options=list(employee_labels.keys()),
            format_func=lambda employee_id: employee_labels[employee_id],
            help="Selected employees will be linked to every file saved in this upload.",
            placeholder="Search above and select one or more employees",
            key="upload_selected_employee_ids",
        )

        st.session_state["selected_employee_options"] = {
            employee_id: employee_labels[employee_id]
            for employee_id in selected_employee_ids
        }

        clear_col, metric_col = st.columns([1.1, 1], gap="large")
        with clear_col:
            if st.button("Clear Employee Selection", use_container_width=True):
                clear_employee_selection()
                st.rerun()
        with metric_col:
            st.metric("Employees Linked", len(selected_employee_ids))

        if selected_employee_ids:
            st.caption("Current selection:")
            st.markdown(
                "\n".join(
                    f"- {employee_labels[employee_id]}"
                    for employee_id in selected_employee_ids
                )
            )
        st.caption(
            "The selected employees will be associated with each uploaded file in this submission."
        )

if submitted:
    if not uploaded_files:
        st.warning("Select at least one file to upload.")
    else:
        asset_service = get_asset_service()
        saved_files: list[str] = []

        for uploaded_file in uploaded_files:
            asset_input = AssetCreateInput(
                file_name=uploaded_file.name,
                platform=platform.strip(),
                source_label=source_label.strip(),
                uploader=uploader.strip(),
                notes=notes.strip(),
            )
            asset_service.create_asset(
                asset_input=asset_input,
                content=uploaded_file.getvalue(),
                employee_ids=selected_employee_ids,
            )
            saved_files.append(uploaded_file.name)

        st.session_state["upload_result"] = {
            "file_count": len(saved_files),
            "employee_count": len(selected_employee_ids),
            "saved_files": saved_files,
        }
        clear_employee_selection()
        st.rerun()
