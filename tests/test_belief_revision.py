"""Tests for AGM-inspired belief revision when new facts arrive."""

from pathlib import Path

from src.reasoner import BeliefRevisionEngine, KnowledgeBase

BASE_DIR = Path(__file__).resolve().parent.parent
KB = KnowledgeBase.from_yaml(BASE_DIR / "data" / "knowledge_base" / "rules.yaml")


def test_belief_revision_bird_to_penguin() -> None:
    engine = BeliefRevisionEngine(KB, entity="Tweety")
    trace = engine.run_sequence([("taxon", "Bird"), ("taxon", "Penguin")])

    assert len(trace) == 2
    assert trace[0].status == "INITIAL"
    assert trace[0].new_belief is True
    assert trace[1].status == "REVISED"
    assert trace[1].previous_belief is True
    assert trace[1].new_belief is False


def test_belief_revision_injured_and_recovered() -> None:
    engine = BeliefRevisionEngine(KB, entity="Sky")
    trace = engine.run_sequence([
        ("taxon", "Robin"),
        ("add_condition", "InjuredWing"),
        ("remove_condition", "InjuredWing"),
    ])

    assert [s.new_belief for s in trace] == [True, False, True]
    assert [s.status for s in trace] == ["INITIAL", "REVISED", "REVISED"]


def test_confirming_fact_keeps_belief_unchanged() -> None:
    engine = BeliefRevisionEngine(KB, entity="Ace")
    trace = engine.run_sequence([("taxon", "Bird"), ("taxon", "Eagle")])

    assert trace[0].new_belief is True
    assert trace[1].new_belief is True
    assert trace[1].status == "CONFIRMED"


def test_noop_condition_addition_is_labelled_accurately() -> None:
    engine = BeliefRevisionEngine(KB, entity="Sky")
    trace = engine.run_sequence([
        ("taxon", "Robin"),
        ("add_condition", "InjuredWing"),
        ("add_condition", "InjuredWing"),
    ])

    assert len(engine.conditions) == 1
    assert trace[-1].status == "CONFIRMED"
    assert trace[-1].fact_added == "condition_already_present(Sky, InjuredWing)"
    assert trace[-1].new_belief == trace[-1].previous_belief


def test_removing_inactive_condition_does_not_claim_recovery() -> None:
    engine = BeliefRevisionEngine(KB, entity="Sky")
    trace = engine.run_sequence([("taxon", "Robin"), ("remove_condition", "InjuredWing")])

    assert trace[-1].fact_added == "condition_not_present(Sky, InjuredWing)"
    assert trace[-1].status == "CONFIRMED"
    assert "recovered(" not in trace[-1].fact_added


def test_penguin_condition_does_not_hide_permanent_flightlessness() -> None:
    engine = BeliefRevisionEngine(KB, entity="Pingu")
    trace = engine.run_sequence([("taxon", "Penguin"), ("add_condition", "InjuredWing")])

    assert trace[-1].new_belief is False
    assert trace[-1].winning_rule_id == "C01"
    assert trace[-1].conditions == ("InjuredWing",)
