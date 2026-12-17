"""Tests for KnowledgeBase loading, rule count (>=16), and Wikidata dataset prep."""

from pathlib import Path

import pytest

from src.reasoner import KnowledgeBase, Rule, prepare_dataset

BASE_DIR = Path(__file__).resolve().parent.parent
RULES_PATH = BASE_DIR / "data" / "knowledge_base" / "rules.yaml"


def test_knowledge_base_has_at_least_16_rules() -> None:
    kb = KnowledgeBase.from_yaml(RULES_PATH)
    assert kb.rule_count() >= 16


def test_taxonomy_ancestors_order() -> None:
    kb = KnowledgeBase.from_yaml(RULES_PATH)
    ancestors = kb.ancestors("EmperorPenguin")
    assert ancestors[0] == "EmperorPenguin"
    assert "Penguin" in ancestors
    assert "FlightlessBird" in ancestors
    assert "Bird" in ancestors


def test_specificity_distance() -> None:
    kb = KnowledgeBase.from_yaml(RULES_PATH)
    assert kb.specificity_distance("Penguin", "Penguin") == 0
    assert kb.specificity_distance("Penguin", "Bird") == 2
    assert kb.specificity_distance("Penguin", "Raptor") is None


def test_prepare_dataset_offline_fallback(tmp_path: Path) -> None:
    df = prepare_dataset(tmp_path, try_online=False)
    assert len(df) >= 10
    assert {"qid", "label", "taxon_name", "category", "typical_flies"}.issubset(df.columns)
    assert (tmp_path / "data" / "processed" / "birds_dataset.csv").exists()


def test_reject_unknown_rule_kind() -> None:
    rule = Rule("X1", "Bird", "flies", True, "excepion", 1, "Typo.")
    with pytest.raises(ValueError, match="unknown kind"):
        KnowledgeBase({"Bird": "Animal"}, [rule])


def test_reject_non_boolean_rule_value() -> None:
    rule = Rule("X1", "Bird", "flies", "false", "default", 1, "Wrong type.")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="value must be Boolean"):
        KnowledgeBase({"Bird": "Animal"}, [rule])


def test_reject_duplicate_rule_ids() -> None:
    rules = [
        Rule("X1", "Bird", "flies", True, "default", 1, "First."),
        Rule("X1", "Penguin", "flies", False, "exception", 2, "Duplicate."),
    ]
    with pytest.raises(ValueError, match="Duplicate rule id"):
        KnowledgeBase({"Bird": "Animal", "Penguin": "Bird"}, rules)
