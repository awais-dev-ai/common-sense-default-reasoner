"""Streamlit entry point for the reasoning workbench."""

from __future__ import annotations

import streamlit as st

from ui.controls import init_session, render_controls, render_guide
from ui.data import load_resources
from ui.inference import evidence_context, verdict_context
from ui.reference import details_context, properties_context
from ui.render import inject_styles, render
from ui.settings import PROJECT_SUBTITLE, PROJECT_TITLE
from ui.state import state_context
from ui.timeline import revision_rows

FULL_TITLE = f"{PROJECT_TITLE}: {PROJECT_SUBTITLE}"


def main() -> None:
    """Render the single-page workbench."""
    st.set_page_config(
        page_title=FULL_TITLE,
        page_icon="🐦",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_styles()

    knowledge_base, birds_df, markov = load_resources()
    init_session(knowledge_base)

    render("topbar.html", full_title=FULL_TITLE)
    rail_column, work_column = st.columns([0.95, 2.2], gap="large")

    with rail_column:
        engine = st.session_state.engine
        render_controls(knowledge_base, engine)
        engine = st.session_state.engine

    with work_column:
        result = engine.current_result
        flies = result.value if result else None

        if result and result.value is False:
            without_conditions = engine.reasoner.query_without_conditions(
                engine.entity,
                engine.taxon,
                engine.prop,
            )
        else:
            without_conditions = result

        is_taxonomic_exception = bool(
            result
            and result.value is False
            and without_conditions
            and without_conditions.value is False
            and without_conditions.winning_rule
            and without_conditions.winning_rule.kind == "exception"
        )
        confirmed = bool(
            engine.trace
            and engine.trace[-1].status == "CONFIRMED"
            and flies is True
        )

        state = markov.map_reasoning_to_state(
            flies=flies,
            conditions=engine.conditions,
            is_taxonomic_exception=is_taxonomic_exception,
            confirmed=confirmed,
        )

        reasoning_tab, properties_tab, reference_tab, guide_tab = st.tabs(
            ["Reasoning", "Properties", "Reference", "Guide"]
        )

        with reasoning_tab:
            if engine.trace:
                render("hero.html", **verdict_context(engine, result))
                render("state.html", **state_context(markov, state))
                render("evidence.html", **evidence_context(knowledge_base, engine, result))
                render("revisions.html", rows=revision_rows(engine))
            else:
                render("empty.html")

        with properties_tab:
            if engine.trace and result and result.value is not None and engine.taxon != "Unknown":
                render("properties.html", **properties_context(knowledge_base, engine))
            else:
                st.html(
                    '<div class="work-panel empty-note">No inferred properties are available for this case.</div>'
                )

        with reference_tab:
            render("details.html", **details_context(knowledge_base, birds_df, markov))

        with guide_tab:
            render_guide()


if __name__ == "__main__":
    main()
