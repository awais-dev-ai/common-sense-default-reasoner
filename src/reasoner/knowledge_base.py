"""Taxonomic knowledge base and commonsense default/exception rules."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import networkx as nx
import yaml

RuleKind = Literal["default", "exception", "contextual_exception"]
RULE_KINDS = frozenset({"default", "exception", "contextual_exception"})


def _validate_rule(rule: Rule) -> None:
    """Reject malformed rules before they can silently alter reasoning."""
    for field_name in ("id", "subject", "property", "description"):
        value = getattr(rule, field_name)
        if not isinstance(value, str):
            raise ValueError(f"Rule field {field_name!r} must be a string.")
    if not rule.id or not rule.subject or not rule.property:
        raise ValueError(f"Rule {rule.id!r}: id, subject, and property must be non-empty.")
    if type(rule.value) is not bool:
        raise ValueError(f"Rule {rule.id!r}: value must be Boolean, got {rule.value!r}.")
    if rule.kind not in RULE_KINDS:
        raise ValueError(f"Rule {rule.id!r}: unknown kind {rule.kind!r}.")
    if type(rule.priority) is not int:
        raise ValueError(f"Rule {rule.id!r}: priority must be an integer.")


@dataclass(frozen=True)
class Rule:
    """A single commonsense default, taxonomic exception, or contextual exception."""

    id: str
    subject: str
    property: str
    value: bool
    kind: RuleKind
    priority: int
    description: str


class KnowledgeBase:
    """Stores the bird taxonomy DAG and commonsense rules."""

    def __init__(self, taxonomy: dict[str, str], rules: list[Rule]) -> None:
        """Validate and store taxonomy edges and commonsense rules."""
        self.graph = nx.DiGraph()
        for child, parent in taxonomy.items():
            if not isinstance(child, str) or not isinstance(parent, str) or not child or not parent:
                raise ValueError("Taxonomy names must be non-empty strings.")
            self.graph.add_edge(child, parent)

        self.rules = rules
        seen_ids: set[str] = set()
        for rule in rules:
            _validate_rule(rule)
            if rule.id in seen_ids:
                raise ValueError(f"Duplicate rule id: {rule.id!r}.")
            seen_ids.add(rule.id)

    @classmethod
    def from_yaml(cls, path: Path) -> "KnowledgeBase":
        """Load taxonomy and rules from a YAML file."""
        data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(data, dict):
            raise ValueError(f"Knowledge base must contain a mapping: {path}.")

        taxonomy = data.get("taxonomy", {})
        raw_rules = data.get("rules", [])
        if not isinstance(taxonomy, dict):
            raise ValueError("'taxonomy' must be a mapping.")
        if not isinstance(raw_rules, list):
            raise ValueError("'rules' must be a list.")

        rules = [Rule(**item) for item in raw_rules]
        return cls(taxonomy=taxonomy, rules=rules)

    def ancestors(self, concept: str) -> list[str]:
        """Return concept followed by its ancestors ordered from most specific to general."""
        if concept not in self.graph:
            return [concept]
        lengths = nx.single_source_shortest_path_length(self.graph, concept)
        return [node for node, _ in sorted(lengths.items(), key=lambda kv: kv[1])]

    def specificity_distance(self, concept: str, ancestor: str) -> int | None:
        """Return hop distance from concept to ancestor, or None if not an ancestor."""
        if concept == ancestor:
            return 0
        if concept not in self.graph or ancestor not in self.graph:
            return None
        try:
            return int(nx.shortest_path_length(self.graph, concept, ancestor))
        except nx.NetworkXNoPath:
            return None

    def all_concepts(self) -> list[str]:
        """Return all taxonomic concepts excluding the root Animal."""
        return sorted(n for n in self.graph.nodes if n != "Animal")

    def contextual_conditions(self) -> list[str]:
        """Return all contextual exception subjects defined in the KB."""
        return sorted({r.subject for r in self.rules if r.kind == "contextual_exception"})

    def rule_count(self) -> int:
        """Total number of rules in the knowledge base."""
        return len(self.rules)
