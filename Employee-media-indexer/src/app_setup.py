import streamlit as st

from src.db import get_connection, init_db
from src.demo_data_service import DemoDataService
from src.service_registry import get_employee_service


def initialize_app() -> None:
    """Run shared application startup tasks."""
    init_db()
    if _reference_data_missing():
        _ensure_reference_data_loaded.clear()
    _ensure_reference_data_loaded()


@st.cache_resource(show_spinner=False)
def _ensure_reference_data_loaded() -> None:
    """Load stable local reference data once per app process."""
    get_employee_service().ensure_seed_data()
    DemoDataService().ensure_demo_data()


def _reference_data_missing() -> bool:
    with get_connection() as connection:
        has_employee = (
            connection.execute("SELECT 1 FROM employees LIMIT 1").fetchone() is not None
        )
        has_demo_asset = (
            connection.execute(
                """
                SELECT 1
                FROM assets
                WHERE external_file_id LIKE 'demo-%'
                LIMIT 1
                """
            ).fetchone()
            is not None
        )

    return not has_employee or not has_demo_asset
