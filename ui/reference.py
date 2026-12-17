"""Inferred properties and reference-table presentation."""

from __future__ import annotations

from typing import Any

from src.reasoner import (
    BeliefRevisionEngine,
    BirdFlightMarkovModel,
    DefaultReasoner,
    KnowledgeBase,
)

from .render import escape, fmt_bool, pretty_prop, pretty_state
from .settings import KIND_LABELS


def properties_context(knowledge_base: KnowledgeBase, engine: BeliefRevisionEngine) -> dict[str, str]:
    """Build the true/false property groups for the current belief."""
    results = DefaultReasoner(knowledge_base).infer_all_properties(
        engine.entity,
        engine.taxon,
        engine.conditions,
    )
    true_props: list[tuple[str, Any]] = []
    false_props: list[tuple[str, Any]] = []
    for prop, result in results.items():
        if result.value is True:
            true_props.append((prop, result))
        elif result.value is False:
            false_props.append((prop, result))

    def chips(items: list[tuple[str, Any]], modifier: str) -> str:
        if not items:
            return '<span class="muted-note">None</span>'
        return "".join(
            f'<span class="prop-chip prop-chip--{modifier}" title="{escape(result.reason)}">'
            f"{escape(pretty_prop(prop))}</span>"
            for prop, result in items
        )

    return {
        "true_count": str(len(true_props)),
        "false_count": str(len(false_props)),
        "true_chips": chips(true_props, "yes"),
        "false_chips": chips(false_props, "no"),
    }


def _stat(value: str, label: str) -> str:
    """Render one summary statistic."""
    return (
        f'<div class="stat"><p class="stat__value">{escape(value)}</p>'
        f'<p class="stat__label">{escape(label)}</p></div>'
    )


def details_context(
    knowledge_base: KnowledgeBase,
    birds_df: Any,
    markov: BirdFlightMarkovModel,
) -> dict[str, str]:
    """Build the rule table, Markov matrix and dataset summary."""
    flying = int(birds_df["typical_flies"].sum())
    flightless = len(birds_df) - flying

    stats = "".join(
        [
            _stat(str(knowledge_base.rule_count()), "rules"),
            _stat(str(len(birds_df)), "species"),
            _stat(str(flying), "flying species"),
            _stat(str(flightless), "flightless species"),
        ]
    )

    rule_rows = "".join(
        "<tr>"
        f'<td class="mono">{escape(rule.id)}</td>'
        f"<td>{escape(rule.subject)}</td>"
        f'<td class="mono">{escape(rule.property)}</td>'
        f"<td>{fmt_bool(rule.value)}</td>"
        f'<td><span class="badge badge--{rule.kind}">'
        f"{escape(KIND_LABELS.get(rule.kind, rule.kind))}</span></td>"
        f'<td class="num">{rule.priority}</td>'
        f'<td class="desc">{escape(rule.description)}</td>'
        "</tr>"
        for rule in knowledge_base.rules
    )
    rules_table = (
        '<table class="data-table">'
        '<caption class="sr-only">Commonsense rules in the knowledge base</caption>'
        "<thead><tr><th>ID</th><th>Subject</th><th>Property</th><th>Value</th>"
        "<th>Type</th><th>Priority</th><th>Description</th></tr></thead>"
        f"<tbody>{rule_rows}</tbody></table>"
    )

    matrix_header = "".join(f"<th>{escape(pretty_state(state))}</th>" for state in markov.states)
    matrix_rows: list[str] = []
    for row_index, source in enumerate(markov.states):
        cells: list[str] = []
        for col_index, _target in enumerate(markov.states):
            value = float(markov.matrix[row_index, col_index])
            absorbing = (
                " matrix-absorbing"
                if row_index == col_index and abs(value - 1.0) < 1e-9
                else ""
            )
            cells.append(f'<td class="num{absorbing}">{value:.2f}</td>')
        matrix_rows.append(
            f'<tr><th scope="row">{escape(pretty_state(source))}</th>{"".join(cells)}</tr>'
        )
    markov_table = (
        '<table class="data-table data-table--matrix">'
        '<caption class="sr-only">Markov transition matrix</caption>'
        f"<thead><tr><th>From / To</th>{matrix_header}</tr></thead>"
        f'<tbody>{"".join(matrix_rows)}</tbody></table>'
    )

    return {
        "stats": stats,
        "rule_count": str(knowledge_base.rule_count()),
        "rules_table": rules_table,
        "markov_table": markov_table,
        "species_count": str(len(birds_df)),
    }
