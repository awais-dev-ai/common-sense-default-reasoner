"""Case selection and custom-case controls for the workbench rail."""

from __future__ import annotations

import streamlit as st

from src.reasoner import BeliefRevisionEngine, KnowledgeBase

from .render import escape, render
from .settings import CASE_GUIDE, DEFAULT_PRESET, PRESETS


def _make_engine(knowledge_base: KnowledgeBase, entity: str, facts: list[tuple[str, str]]) -> BeliefRevisionEngine:
    """Build a belief-revision engine for a named scenario."""
    engine = BeliefRevisionEngine(knowledge_base, entity=entity)
    engine.run_sequence(facts)
    return engine


def init_session(knowledge_base: KnowledgeBase) -> None:
    """Create the default case on first load and track the active case."""
    if "engine" not in st.session_state:
        entity, facts = PRESETS[DEFAULT_PRESET]
        st.session_state.engine = _make_engine(knowledge_base, entity, facts)
        st.session_state.active_preset = DEFAULT_PRESET
    else:
        st.session_state.setdefault("active_preset", None)


def _load_preset(knowledge_base: KnowledgeBase, label: str) -> None:
    """Load a case and refresh the controls."""
    entity, facts = PRESETS[label]
    engine = _make_engine(knowledge_base, entity, facts)
    st.session_state.engine = engine
    st.session_state.active_preset = label
    st.session_state.entity_input = entity
    final_taxon = next((value for kind, value in reversed(facts) if kind == "taxon"), None)
    if final_taxon:
        st.session_state.taxon_input = final_taxon
    final_condition = next(
        (
            value
            for kind, value in reversed(facts)
            if kind == "add_condition" and value in engine.conditions
        ),
        None,
    )
    if final_condition:
        st.session_state.condition_input = final_condition
    st.rerun()


def _mark_custom() -> None:
    """Record that the current case no longer matches a preset."""
    st.session_state.active_preset = None


def _render_presets(knowledge_base: KnowledgeBase) -> None:
    """Render all cases as a compact active-state list."""
    for label in PRESETS:
        active = st.session_state.get("active_preset") == label
        if st.button(
            label,
            key=f"preset::{label}",
            type="primary" if active else "secondary",
            width="stretch",
        ):
            _load_preset(knowledge_base, label)


def _reset_case(knowledge_base: KnowledgeBase) -> None:
    """Reset the engine and sync widgets; runs before widgets are re-instantiated."""
    name = (st.session_state.get("entity_input") or "").strip() or "Tweety"
    st.session_state.engine = BeliefRevisionEngine(knowledge_base, entity=name)
    st.session_state.entity_input = name
    st.session_state.taxon_input = "Bird"
    _mark_custom()


def _render_custom_case(knowledge_base: KnowledgeBase, engine: BeliefRevisionEngine) -> None:
    """Render the bird, taxon and condition inputs."""
    with st.expander("Custom case", expanded=False):
        entity_input = st.text_input("Bird name", key="entity_input")
        selected_taxon = st.selectbox("Bird type", knowledge_base.all_concepts(), key="taxon_input")
        selected_condition = st.selectbox(
            "Temporary condition",
            knowledge_base.contextual_conditions(),
            key="condition_input",
        )

        if st.button("Apply bird type", type="primary", width="stretch", key="apply_taxon"):
            name = (entity_input or "").strip() or "BirdEntity"
            # A renamed bird starts a fresh trace so the revision log stays truthful.
            target = engine if name == engine.entity else BeliefRevisionEngine(knowledge_base, entity=name)
            target.apply_fact("taxon", selected_taxon)
            st.session_state.engine = target
            _mark_custom()
            st.rerun()

        add_col, remove_col = st.columns(2, gap="small")
        if add_col.button(
            "Add condition",
            width="stretch",
            key="add_condition",
            disabled=selected_condition in engine.conditions,
        ):
            engine.apply_fact("add_condition", selected_condition)
            _mark_custom()
            st.rerun()
        if remove_col.button(
            "Remove condition",
            width="stretch",
            key="remove_condition",
            disabled=selected_condition not in engine.conditions,
        ):
            engine.apply_fact("remove_condition", selected_condition)
            _mark_custom()
            st.rerun()

        st.button(
            "Reset case",
            width="stretch",
            key="reset_session",
            on_click=_reset_case,
            kwargs={"knowledge_base": knowledge_base},
        )


def render_guide() -> None:
    """Render a short explanation of rules, revision and each case."""
    cases = "".join(
        f"<li><strong>{escape(label)}</strong> {escape(CASE_GUIDE.get(label, ''))}</li>"
        for label in PRESETS
    )
    render("guide.html", cases=cases)


def render_controls(knowledge_base: KnowledgeBase, engine: BeliefRevisionEngine) -> None:
    """Render the rail heading, case list and custom-case builder."""
    render("rail.html")
    _render_presets(knowledge_base)

    st.session_state.setdefault("entity_input", engine.entity)
    st.session_state.setdefault(
        "taxon_input",
        engine.taxon if engine.taxon in knowledge_base.all_concepts() else "Bird",
    )
    st.session_state.setdefault("condition_input", knowledge_base.contextual_conditions()[0])
    _render_custom_case(knowledge_base, engine)
