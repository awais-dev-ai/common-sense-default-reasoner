"""Streamlit regression tests for verdict, revision, and Markov-state consistency."""

from __future__ import annotations

import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.reasoner import KnowledgeBase

BASE_DIR = Path(__file__).resolve().parent.parent


def _html(app: AppTest) -> str:
    """Return rendered HTML fragments as one searchable string."""
    return "\n".join(item.value for item in app.html)


def _run_app() -> AppTest:
    """Run a fresh app instance without exceptions."""
    app = AppTest.from_file(str(BASE_DIR / "app.py"), default_timeout=30)
    app.run()
    assert not app.exception
    return app


def _current_markov_state(rendered: str) -> str | None:
    """Extract the currently highlighted state-chip label."""
    match = re.search(r'state-chip state-chip--current">([^<]+)</span>', rendered)
    return match.group(1) if match else None


def test_penguin_temporary_condition_keeps_taxonomic_flightlessness() -> None:
    app = _run_app()
    app.button(key="preset::Tweety / Penguin").click()
    app.run()

    condition = app.selectbox(key="condition_input")
    condition.set_value("InjuredWing")
    app.run()
    app.button(key="add_condition").click()
    app.run()

    rendered = _html(app)
    assert "The <strong>Penguin</strong> exception overrides" in rendered
    assert "Active temporary conditions do not restore flight." in rendered
    assert "An active condition temporarily overrides the flight default." not in rendered
    assert _current_markov_state(rendered) == "Taxonomic Flightless"
    assert not app.exception


def test_inactive_remove_condition_is_disabled_in_ui() -> None:
    app = _run_app()
    condition = app.selectbox(key="condition_input")
    condition.set_value("InjuredWing")
    app.run()

    assert app.button(key="remove_condition").disabled
    assert not app.button(key="add_condition").disabled
    assert not app.exception


def test_preset_sync_and_confirmed_flying_state_selection() -> None:
    app = _run_app()
    app.button(key="preset::Tweety / Penguin").click()
    app.run()

    app.text_input(key="entity_input").set_value("Ace")
    app.selectbox(key="taxon_input").set_value("Bird")
    app.button(key="apply_taxon").click()
    app.run()

    app.selectbox(key="taxon_input").set_value("Eagle")
    app.button(key="apply_taxon").click()
    app.run()

    rendered = _html(app)
    assert _current_markov_state(rendered) == "Confirmed Flying"

    app.button(key="preset::Pip / Molting").click()
    app.run()

    assert app.selectbox(key="condition_input").value == "Molting"
    assert app.selectbox(key="taxon_input").value == "Eagle"

    sky_button = next(button for button in app.button if button.label.startswith("Sky"))
    sky_button.click()
    app.run()

    rendered = _html(app)
    assert "Sky can fly" in rendered
    assert "recovered(Sky, InjuredWing)" in rendered
    assert not app.exception


def test_details_renders_dynamic_rule_count() -> None:
    app = _run_app()
    rendered = _html(app)

    match = re.search(r"The (\d+) rules, Markov transitions", rendered)
    assert match is not None
    kb = KnowledgeBase.from_yaml(BASE_DIR / "data" / "knowledge_base" / "rules.yaml")
    assert int(match.group(1)) == kb.rule_count()
    assert "${rule_count}" not in rendered
    assert not app.exception
