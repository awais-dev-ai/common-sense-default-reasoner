"""Revision-log presentation for the workbench."""

from __future__ import annotations

from src.reasoner import BeliefRevisionEngine

from .render import escape, fmt_bool
from .settings import STATUS_LABELS


def revision_rows(engine: BeliefRevisionEngine) -> str:
    """Render every revision step as a compact log row."""
    rows: list[str] = []
    for step in engine.trace:
        status = STATUS_LABELS.get(step.status, step.status.title())
        rows.append(
            '<li class="revision">'
            f'<span class="revision__step mono">{step.step}</span>'
            '<div class="revision__body">'
            '<div class="revision__top">'
            f'<span class="revision__fact mono">{escape(step.fact_added)}</span>'
            f'<span class="badge badge--{step.status.lower()}">{escape(status)}</span>'
            "</div>"
            '<p class="revision__change">'
            f'<span>{fmt_bool(step.previous_belief)}</span>'
            '<span class="revision__arrow" aria-hidden="true">→</span>'
            f'<strong>{fmt_bool(step.new_belief)}</strong>'
            f'<span class="revision__rule mono">{escape(step.winning_rule_id)}</span>'
            "</p>"
            f'<p class="revision__detail">{escape(step.explanation)}</p>'
            "</div></li>"
        )
    return "".join(rows)
