"""Shared Streamlit building blocks: styling, page header, error handling, downloads."""
from __future__ import annotations

import html
import logging
from contextlib import contextmanager

import pandas as pd
import streamlit as st

from ui.services import InputError, ResultFileError, load_result, result_path

log = logging.getLogger("population_studio")
if not log.handlers:
    _h = logging.StreamHandler()
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)

APP_NAME = "Population Interpolation Studio"
APP_SUBTITLE = "Numerical Analysis Project 22 — Newton Forward & Backward Interpolation"

CSS = """
<style>
:root { --pis-indigo:#4f46e5; --pis-indigo-dark:#3730a3; --pis-ink:#1b2140;
        --pis-muted:#5b6385; --pis-line:#dde1ee; --pis-card:#ffffff; }
.block-container { padding-top: 3rem; max-width: 1280px; }
h1, h2, h3 { letter-spacing: -0.01em; color: var(--pis-ink); }
.pis-hero { border-left: 4px solid var(--pis-indigo); padding: 0.2rem 0 0.2rem 1rem;
            margin-bottom: 1.2rem; }
.pis-hero .pis-kicker { font-size: 0.78rem; font-weight: 600; text-transform: uppercase;
            letter-spacing: 0.08em; color: var(--pis-indigo); margin: 0; }
.pis-hero h1 { font-size: 2.05rem; font-weight: 700; margin: 0.15rem 0 0.25rem 0;
            padding: 0; }
.pis-hero p { color: var(--pis-muted); font-size: 1.02rem; margin: 0; }
div[data-testid="stMetric"] { background: var(--pis-card); border: 1px solid var(--pis-line);
            border-radius: 0.75rem; padding: 0.85rem 1rem; }
div[data-testid="stMetricLabel"] p { color: var(--pis-muted); font-weight: 600; }
.pis-result { background: var(--pis-card); border: 1px solid var(--pis-line);
            border-radius: 0.9rem; padding: 1.2rem 1.4rem; margin: 0.4rem 0 1rem 0; }
.pis-result .pis-label { font-size: 0.8rem; font-weight: 600; letter-spacing: 0.06em;
            text-transform: uppercase; color: var(--pis-muted); margin: 0; }
.pis-result .pis-value { font-size: 2.3rem; font-weight: 700; color: var(--pis-ink);
            font-variant-numeric: tabular-nums; margin: 0.2rem 0; }
.pis-result .pis-meta { color: var(--pis-muted); margin: 0; }
.pis-tag { display: inline-block; padding: 0.12rem 0.6rem; border-radius: 999px;
            font-size: 0.78rem; font-weight: 600; margin-right: 0.35rem; }
.pis-tag.interp { background:#e0e7ff; color:#3730a3; }
.pis-tag.extrap { background:#fde8d7; color:#9a3412; }
.pis-tag.census { background:#dcfce7; color:#166534; }
.pis-tag.window { background:#fef3c7; color:#92400e; }
.pis-step { background: var(--pis-card); border: 1px solid var(--pis-line);
            border-radius: 0.75rem; padding: 0.8rem 0.95rem; height: 100%; }
.pis-step b { color: var(--pis-indigo-dark); }
.pis-step p { color: var(--pis-muted); font-size: 0.9rem; margin: 0.25rem 0 0 0; }
section[data-testid="stSidebar"] .pis-brand { padding: 0.2rem 0 0.6rem 0; }
section[data-testid="stSidebar"] .pis-brand b { font-size: 1.05rem; color: #ffffff; }
section[data-testid="stSidebar"] .pis-brand span { font-size: 0.78rem; color: #aab4dc; }
</style>
"""

TAGS = {
    "interpolation": ("interp", "Interpolated estimate"),
    "extrapolation": ("extrap", "Extrapolated projection"),
    "census count": ("census", "Census year (actual count available)"),
    "outside window": ("window", "Outside the chosen window"),
}


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def sidebar_brand():
    st.sidebar.markdown(
        f'<div class="pis-brand"><b>{APP_NAME}</b><br>'
        '<span>NA Project 22 · Census interpolation</span></div>',
        unsafe_allow_html=True)


def page_header(title: str, subtitle: str, kicker: str = APP_SUBTITLE):
    st.markdown(
        f'<div class="pis-hero"><p class="pis-kicker">{html.escape(kicker)}</p>'
        f'<h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>',
        unsafe_allow_html=True)


def tag(classification: str) -> str:
    cls, text = TAGS.get(classification, ("interp", classification))
    return f'<span class="pis-tag {cls}">{html.escape(text)}</span>'


def result_card(label: str, value: str, meta: str, tags_html: str = ""):
    st.markdown(
        f'<div class="pis-result"><p class="pis-label">{html.escape(label)}</p>'
        f'<p class="pis-value">{html.escape(value)}</p>'
        f'<p class="pis-meta">{tags_html}{html.escape(meta)}</p></div>',
        unsafe_allow_html=True)


@contextmanager
def guarded(action: str):
    """Show input problems and failures as friendly messages; log the details."""
    try:
        yield
    except InputError as exc:
        st.error(str(exc), icon=":material/error:")
    except ResultFileError as exc:
        st.warning(str(exc), icon=":material/folder_off:")
    except Exception:  # pragma: no cover - unexpected failure path
        log.exception("unexpected error during %s", action)
        st.error(f"Something went wrong during {action}. The details were written to the "
                 "application log in the terminal.", icon=":material/report:")


@st.cache_data(show_spinner=False)
def _cached_result(name: str, path: str, mtime: float) -> pd.DataFrame:
    return load_result(name)


def saved_result(name: str) -> pd.DataFrame:
    """Load results/<name>, cached until the file changes (e.g. after regeneration)."""
    path = result_path(name)
    mtime = path.stat().st_mtime if path.is_file() else -1.0
    return _cached_result(name, str(path), mtime)


def csv_download(df: pd.DataFrame, file_name: str, label: str = "Download CSV", key=None):
    st.download_button(label, df.to_csv(index=False).encode("utf-8"), file_name=file_name,
                       mime="text/csv", icon=":material/download:", key=key or file_name)


def file_download(path, label: str, mime: str, key=None):
    """Download button for a project file, or a notice when it is missing."""
    if path.is_file():
        st.download_button(label, path.read_bytes(), file_name=path.name, mime=mime,
                           icon=":material/download:", key=key or str(path))
        return True
    st.warning(f"{path.name} is not available in {path.parent.name}/.",
               icon=":material/folder_off:")
    return False


def population_column(label: str, help_text: str | None = None):
    return st.column_config.NumberColumn(label, format="localized", help=help_text)


def readable(df: pd.DataFrame):
    """(display copy, column_config) with persons rounded and grouped, percentages to 3 dp.

    Only the on-screen copy is rounded; CSV downloads always use the unrounded values.
    """
    show = df.copy()
    config = {}
    for col in show.columns:
        if not pd.api.types.is_numeric_dtype(show[col]) or pd.api.types.is_bool_dtype(show[col]):
            continue
        name = col.lower()
        if "pct" in name or "growth" in name or name in ("t", "k_per_year"):
            fmt = "%.6f" if name == "k_per_year" else "%.3f"
            config[col] = st.column_config.NumberColumn(col, format=fmt)
        elif name in ("year", "target_year", "degree", "n", "newton_degree"):
            config[col] = st.column_config.NumberColumn(col, format="%d")
        elif show[col].abs().max(skipna=True) >= 1000:
            show[col] = show[col].round()
            config[col] = st.column_config.NumberColumn(col, format="localized")
    return show, config


def show_table(df: pd.DataFrame, **kwargs):
    show, config = readable(df)
    config.update(kwargs.pop("column_config", {}) or {})
    kwargs.setdefault("placeholder", "")
    st.dataframe(show, hide_index=True, width="stretch", column_config=config, **kwargs)
