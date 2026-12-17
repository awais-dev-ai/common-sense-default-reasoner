"""Tests for non-monotonic default reasoning and exception resolution."""

from pathlib import Path

import pytest

from src.reasoner import DefaultReasoner, KnowledgeBase, Rule

BASE_DIR = Path(__file__).resolve().parent.parent
KB = KnowledgeBase.from_yaml(BASE_DIR / "data" / "knowledge_base" / "rules.yaml")


def test_general_bird_flies_by_default() -> None:
    res = DefaultReasoner(KB).query("Tweety", "Bird", "flies")
    assert res.value is True
    assert res.winning_rule is not None
    assert res.winning_rule.id == "R01"


def test_songbird_inherits_flight_and_singing() -> None:
    reasoner = DefaultReasoner(KB)
    assert reasoner.query("Sky", "Robin", "flies").value is True
    assert reasoner.query("Sky", "Robin", "sings").value is True


def test_penguin_overrides_default_flight() -> None:
    res = DefaultReasoner(KB).query("Pingu", "Penguin", "flies")
    assert res.value is False
    assert res.winning_rule is not None
    assert res.winning_rule.id == "E02"
    assert any(r.id == "R01" for r in res.overridden_rules)


def test_ostrich_emu_kiwi_are_flightless() -> None:
    reasoner = DefaultReasoner(KB)
    for taxon in ("Ostrich", "Emu", "Kiwi"):
        assert reasoner.query(taxon, taxon, "flies").value is False


def test_injured_wing_overrides_flying_bird() -> None:
    res = DefaultReasoner(KB).query("Sky", "Robin", "flies", conditions=["InjuredWing"])
    assert res.value is False
    assert res.winning_rule is not None
    assert res.winning_rule.id == "C01"


def test_molting_and_hatchling_override_flying_raptor() -> None:
    reasoner = DefaultReasoner(KB)
    assert reasoner.query("Pip", "Eagle", "flies", conditions=["Molting"]).value is False
    assert reasoner.query("Chick", "Hawk", "flies", conditions=["Hatchling"]).value is False


def test_query_without_conditions_preserves_permanent_exception() -> None:
    reasoner = DefaultReasoner(KB)
    active = reasoner.query("Pingu", "Penguin", "flies", conditions=["InjuredWing"])
    baseline = reasoner.query_without_conditions("Pingu", "Penguin", "flies")

    assert active.value is False
    assert active.winning_rule is not None
    assert active.winning_rule.kind == "contextual_exception"
    assert baseline.value is False
    assert baseline.winning_rule is not None
    assert baseline.winning_rule.id == "E02"
    assert baseline.winning_rule.kind == "exception"


def test_contradictory_equal_specificity_rules_fail_instead_of_using_yaml_order() -> None:
    rules = [
        Rule("A", "Bird", "flies", True, "default", 1, "Flies."),
        Rule("B", "Bird", "flies", False, "default", 1, "Does not fly."),
    ]
    reasoner = DefaultReasoner(KnowledgeBase({"Bird": "Animal"}, rules))

    with pytest.raises(ValueError, match="Contradictory equal-specificity"):
        reasoner.query("Tweety", "Bird", "flies")
