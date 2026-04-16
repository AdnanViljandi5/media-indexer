from html import escape

import streamlit as st


ENTERPRISE_CSS = """
<style>
:root {
    --emi-bg-top: #f3eee2;
    --emi-bg-bottom: #e9dfca;
    --emi-panel: rgba(255, 252, 246, 0.98);
    --emi-panel-soft: #f6eedc;
    --emi-border: #d3c5a7;
    --emi-border-strong: #bea169;
    --emi-ink: #1f2329;
    --emi-muted: #5b6470;
    --emi-accent: #c9961f;
    --emi-accent-strong: #8e6814;
    --emi-accent-soft: #f0dfb4;
    --emi-shadow: 0 6px 18px rgba(43, 34, 14, 0.05);
}

html,
body,
[class*="css"] {
    font-family: "Aptos", "Segoe UI", "Helvetica Neue", sans-serif;
}

.stApp {
    background: linear-gradient(180deg, var(--emi-bg-top) 0%, var(--emi-bg-bottom) 100%);
    color: var(--emi-ink);
}

[data-testid="stAppViewContainer"] > .main .block-container {
    max-width: 1280px;
    padding-top: 1.4rem;
    padding-bottom: 3rem;
}

h1,
h2,
h3 {
    color: var(--emi-ink);
    letter-spacing: -0.01em;
}

p,
li,
label,
.stCaption {
    color: var(--emi-muted);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1f1b14 0%, #17140f 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}

[data-testid="stSidebarNav"] {
    padding-top: 0.65rem;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: #f0eadf;
}

[data-testid="stSidebarNav"] a {
    border: 1px solid transparent;
    border-radius: 12px;
    margin: 0.12rem 0;
}

[data-testid="stSidebarNav"] a span,
[data-testid="stSidebarNav"] a p {
    color: #f7f3ea !important;
    font-weight: 650;
}

[data-testid="stSidebarNav"] a:hover {
    background: rgba(255, 255, 255, 0.07);
    border-color: rgba(240, 223, 180, 0.16);
}

[data-testid="stSidebarNav"] a[aria-current="page"] {
    background: rgba(201, 150, 31, 0.18);
    border-color: rgba(201, 150, 31, 0.36);
}

[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] .stCaption {
    color: #efe8da;
}

.emi-sidebar-panel {
    margin-top: 0.75rem;
    padding: 0.95rem;
    border: 1px solid rgba(240, 223, 180, 0.18);
    background: rgba(255, 255, 255, 0.04);
    border-radius: 16px;
}

.emi-sidebar-kicker {
    text-transform: uppercase;
    letter-spacing: 0.11em;
    font-size: 0.7rem;
    color: #efc56d;
    margin-bottom: 0.4rem;
    font-weight: 700;
}

.emi-sidebar-title {
    font-size: 1.02rem;
    font-weight: 700;
    color: #fffaf0;
}

.emi-sidebar-note {
    font-size: 0.9rem;
    color: #f0eadf;
    margin-top: 0.38rem;
    line-height: 1.48;
}

.emi-page-header {
    border: 1px solid var(--emi-border);
    border-left: 4px solid var(--emi-accent);
    background: #fffbf5;
    border-radius: 16px;
    padding: 1.1rem 1.25rem;
    margin-bottom: 1rem;
    box-shadow: var(--emi-shadow);
}

.emi-eyebrow {
    color: var(--emi-accent-strong);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-size: 0.71rem;
    font-weight: 700;
    margin-bottom: 0.45rem;
}

.emi-page-header h1 {
    margin: 0;
    font-size: 1.7rem;
    font-weight: 700;
    color: var(--emi-ink);
}

.emi-page-header p {
    margin: 0.38rem 0 0;
    max-width: 56rem;
    color: var(--emi-muted);
    font-size: 0.96rem;
    line-height: 1.56;
}

.emi-section-kicker {
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-size: 0.74rem;
    color: var(--emi-accent-strong);
    font-weight: 700;
    margin-bottom: 0.28rem;
}

.emi-section-title {
    font-size: 1rem;
    font-weight: 700;
    color: var(--emi-ink);
    margin-bottom: 0.18rem;
}

.emi-section-copy {
    color: var(--emi-muted);
    font-size: 0.92rem;
    line-height: 1.52;
    margin-bottom: 0.85rem;
}

.emi-note {
    background: #fff8e8;
    border: 1px solid var(--emi-border);
    border-left: 3px solid var(--emi-accent);
    border-radius: 14px;
    padding: 0.8rem 0.95rem;
    color: var(--emi-muted);
    margin-bottom: 0.9rem;
    line-height: 1.5;
}

.emi-home-card {
    background: var(--emi-panel);
    border: 1px solid var(--emi-border);
    border-radius: 14px;
    padding: 1rem;
    box-shadow: var(--emi-shadow);
    height: 100%;
}

.emi-home-card h3 {
    margin: 0 0 0.45rem;
    font-size: 1.04rem;
}

.emi-home-card p {
    margin: 0;
    color: var(--emi-muted);
    line-height: 1.55;
    font-size: 0.95rem;
}

.emi-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-top: 0.9rem;
}

.emi-chip {
    background: var(--emi-accent-soft);
    color: var(--emi-accent-strong);
    border: 1px solid #d8bc77;
    border-radius: 999px;
    padding: 0.28rem 0.62rem;
    font-weight: 700;
    font-size: 0.74rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.emi-definition-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 0.85rem 1rem;
    margin-top: 0.35rem;
}

.emi-definition-item {
    padding: 0.8rem 0.88rem;
    background: var(--emi-panel-soft);
    border: 1px solid var(--emi-border);
    border-radius: 14px;
    min-height: 80px;
}

.emi-definition-label {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 700;
    color: var(--emi-muted);
    margin-bottom: 0.4rem;
}

.emi-definition-value {
    color: var(--emi-ink);
    font-weight: 600;
    line-height: 1.5;
    word-break: break-word;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid var(--emi-border) !important;
    background: var(--emi-panel);
    border-radius: 16px !important;
    box-shadow: var(--emi-shadow);
}

div[data-testid="stMetric"] {
    background: var(--emi-panel);
    border: 1px solid var(--emi-border);
    border-top: 3px solid rgba(201, 150, 31, 0.82);
    border-radius: 14px;
    padding: 0.85rem 0.95rem;
    box-shadow: var(--emi-shadow);
}

[data-testid="stMetricLabel"] {
    color: var(--emi-muted);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 700;
}

[data-testid="stMetricValue"] {
    color: var(--emi-ink);
    font-weight: 700;
}

div[data-testid="stForm"] {
    border: none;
    background: transparent;
    padding: 0;
}

[data-testid="stFileUploader"] {
    background: rgba(255, 251, 243, 0.82);
    border: 1px dashed var(--emi-border-strong);
    border-radius: 14px;
    padding: 0.8rem;
}

[data-testid="stTextInputRootElement"],
.stTextArea textarea,
[data-baseweb="select"] > div,
[data-baseweb="tag"] {
    border-radius: 14px !important;
}

[data-testid="stTextInputRootElement"],
.stTextArea textarea,
[data-baseweb="select"] > div {
    background: #fffdf8 !important;
    border: 1px solid var(--emi-border) !important;
}

[data-testid="stTextInputRootElement"]:focus-within,
.stTextArea textarea:focus,
[data-baseweb="select"] > div:focus-within {
    border-color: var(--emi-accent) !important;
    box-shadow: 0 0 0 1px rgba(201, 150, 31, 0.16);
}

[data-baseweb="tag"] {
    background: var(--emi-panel-soft) !important;
    border: 1px solid var(--emi-border) !important;
}

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background: #c9961f;
    color: #17130c;
    border: 1px solid #a6730f;
    border-radius: 12px;
    font-weight: 700;
    padding: 0.68rem 1rem;
    min-height: 2.75rem;
    box-shadow: none;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #b8871a;
    color: #17130c;
    border-color: #a6730f;
}

div[data-testid="stPageLink"] a {
    display: block;
    padding: 0.75rem 0.9rem;
    border-radius: 12px;
    border: 1px solid var(--emi-border);
    background: #fffdf8;
    color: var(--emi-ink);
    font-weight: 700;
    text-decoration: none;
    box-shadow: none;
}

div[data-testid="stPageLink"] a:hover {
    border-color: var(--emi-border-strong);
    background: #fff6e3;
}

div[data-testid="stDataFrame"],
div[data-testid="stTable"] {
    background: var(--emi-panel);
    border: 1px solid var(--emi-border);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: none;
}

button[data-baseweb="tab"] {
    border-radius: 12px 12px 0 0;
}

div[data-testid="stAlert"] {
    border-radius: 16px;
}
</style>
"""


def configure_page(page_title: str) -> None:
    st.set_page_config(
        page_title=page_title,
        layout="wide",
        initial_sidebar_state="expanded",
    )


def apply_enterprise_chrome(section_name: str, section_note: str) -> None:
    st.markdown(ENTERPRISE_CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown(
            f"""
            <div class="emi-sidebar-panel">
                <div class="emi-sidebar-kicker">Workspace</div>
                <div class="emi-sidebar-title">Employee Media Indexer</div>
                <div class="emi-sidebar-note">{_escape_text(section_name)}<br>{_escape_text(section_note)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_page_header(eyebrow: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="emi-page-header">
            <div class="emi-eyebrow">{_escape_text(eyebrow)}</div>
            <h1>{_escape_text(title)}</h1>
            <p>{_escape_text(description)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, description: str, kicker: str | None = None) -> None:
    kicker_markup = ""
    if kicker:
        kicker_markup = f'<div class="emi-section-kicker">{_escape_text(kicker)}</div>'

    st.markdown(
        f"""
        {kicker_markup}
        <div class="emi-section-title">{_escape_text(title)}</div>
        <div class="emi-section-copy">{_escape_text(description)}</div>
        """,
        unsafe_allow_html=True,
    )


def render_note(message: str) -> None:
    st.markdown(
        f'<div class="emi-note">{_escape_text(message)}</div>',
        unsafe_allow_html=True,
    )


def render_definition_grid(details: list[tuple[str, str]]) -> None:
    items = []
    for label, value in details:
        items.append(
            f"""
            <div class="emi-definition-item">
                <div class="emi-definition-label">{_escape_text(label)}</div>
                <div class="emi-definition-value">{_escape_text(value)}</div>
            </div>
            """
        )

    st.markdown(
        f'<div class="emi-definition-grid">{"".join(items)}</div>',
        unsafe_allow_html=True,
    )


def render_home_card(title: str, body: str, chips: list[str] | None = None) -> None:
    chip_markup = ""
    if chips:
        chip_markup = '<div class="emi-chip-row">' + "".join(
            f'<div class="emi-chip">{_escape_text(chip)}</div>' for chip in chips
        ) + "</div>"

    st.markdown(
        f"""
        <div class="emi-home-card">
            <h3>{_escape_text(title)}</h3>
            <p>{_escape_text(body)}</p>
            {chip_markup}
        </div>
        """,
        unsafe_allow_html=True,
    )


def _escape_text(value: str) -> str:
    return escape(value).replace("\n", "<br>")
