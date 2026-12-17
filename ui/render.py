"""Shared formatting, template rendering and style injection."""

from __future__ import annotations

import html
from string import Template

import streamlit as st

from .settings import CSS_DIR, CSS_FILES, TEMPLATES_DIR


def escape(value: object) -> str:
    """Escape a value before inserting it into an HTML template."""
    return html.escape(str(value))


def fmt_bool(value: bool | None) -> str:
    """Render a tri-state belief as a short label."""
    if value is None:
        return "—"
    return "Yes" if value else "No"


def pretty_state(state: str) -> str:
    """Turn a Markov state identifier into display text."""
    return state.replace("_", " ")


def pretty_prop(prop: str) -> str:
    """Turn a property identifier into display text."""
    return prop.replace("_", " ").title()


def template(name: str, **context: object) -> str:
    """Load an HTML template and substitute the supplied context."""
    raw = (TEMPLATES_DIR / name).read_text(encoding="utf-8")
    return Template(raw).safe_substitute({key: str(value) for key, value in context.items()})


def render(name: str, **context: object) -> None:
    """Render an HTML template inside the Streamlit page."""
    st.html(template(name, **context))


def inject_styles() -> None:
    """Inject the ordered CSS modules as a single style block."""
    css = "\n".join((CSS_DIR / name).read_text(encoding="utf-8") for name in CSS_FILES)
    st.html(f"<style>{css}</style>")
