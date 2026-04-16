import streamlit as st

from src.admin_service import AdminService
from src.asset_service import AssetService
from src.employee_service import CsvSQLiteEmployeeService, EmployeeService
from src.storage_service import LocalStorageService, StorageService


@st.cache_resource(show_spinner=False)
def get_employee_service() -> EmployeeService:
    """Return the active employee directory implementation.

    Replace this factory when the prototype moves to a real company directory.
    """
    return CsvSQLiteEmployeeService()


@st.cache_resource(show_spinner=False)
def get_storage_service() -> StorageService:
    """Return the active file storage implementation."""
    return LocalStorageService()


@st.cache_resource(show_spinner=False)
def get_asset_service() -> AssetService:
    """Return the asset service with the active storage dependency attached."""
    return AssetService(storage_service=get_storage_service())


@st.cache_resource(show_spinner=False)
def get_admin_service() -> AdminService:
    """Return the read-only admin inspection service."""
    return AdminService()
