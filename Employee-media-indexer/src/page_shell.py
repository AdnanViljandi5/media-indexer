from src.app_setup import initialize_app
from src.ui import apply_enterprise_chrome, configure_page, render_page_header


def initialize_standard_page(
    *,
    page_title: str,
    section_name: str,
    section_note: str,
    eyebrow: str,
    title: str,
    description: str,
) -> None:
    """Apply the shared Streamlit page shell used across the prototype."""
    configure_page(page_title)
    initialize_app()
    apply_enterprise_chrome(
        section_name=section_name,
        section_note=section_note,
    )
    render_page_header(
        eyebrow=eyebrow,
        title=title,
        description=description,
    )
