"""AGM-inspired belief revision engine and exception trace logger."""

from __future__ import annotations

from dataclasses import dataclass

from .default_reasoner import DefaultReasoner, ReasoningResult
from .knowledge_base import KnowledgeBase


@dataclass(frozen=True)
class RevisionStep:
    """Single step in an entity's non-monotonic belief revision trace."""

    step: int
    fact_added: str
    taxon: str
    conditions: tuple[str, ...]
    previous_belief: bool | None
    new_belief: bool | None
    status: str  # "INITIAL" | "REVISED" | "CONFIRMED" | "UNCHANGED"
    winning_rule_id: str
    overridden_rule_ids: str
    explanation: str


class BeliefRevisionEngine:
    """Tracks belief state changes as new taxonomic or contextual facts arrive."""

    def __init__(self, kb: KnowledgeBase, entity: str = "Tweety", prop: str = "flies") -> None:
        """Initialize an empty revision history for one entity and property."""
        self.kb = kb
        self.reasoner = DefaultReasoner(kb)
        self.entity = entity
        self.prop = prop
        self.taxon: str = "Unknown"
        self.conditions: list[str] = []
        self.current_result: ReasoningResult | None = None
        self.trace: list[RevisionStep] = []

    def apply_fact(self, fact_type: str, value: str) -> RevisionStep:
        """Apply a new fact ('taxon', 'add_condition', 'remove_condition') and revise beliefs."""
        prev_val = self.current_result.value if self.current_result else None

        if fact_type == "taxon":
            self.taxon = value
            fact_label = f"is_a({self.entity}, {value})"
        elif fact_type == "add_condition":
            if value in self.conditions:
                fact_label = f"condition_already_present({self.entity}, {value})"
            else:
                self.conditions.append(value)
                fact_label = f"condition({self.entity}, {value})"
        elif fact_type == "remove_condition":
            if value in self.conditions:
                self.conditions.remove(value)
                fact_label = f"recovered({self.entity}, {value})"
            else:
                fact_label = f"condition_not_present({self.entity}, {value})"
        else:
            raise ValueError(f"Unsupported fact_type: {fact_type}")

        new_result = self.reasoner.query(self.entity, self.taxon, self.prop, self.conditions)
        self.current_result = new_result

        if prev_val is None and new_result.value is not None:
            status = "INITIAL"
        elif prev_val != new_result.value:
            status = "REVISED"
        elif len(self.trace) > 0:
            status = "CONFIRMED" if new_result.value is not None else "UNCHANGED"
        else:
            status = "UNCHANGED"

        winning_id = new_result.winning_rule.id if new_result.winning_rule else "-"
        overridden_ids = ", ".join(r.id for r in new_result.overridden_rules) or "-"

        step = RevisionStep(
            step=len(self.trace) + 1,
            fact_added=fact_label,
            taxon=self.taxon,
            conditions=tuple(self.conditions),
            previous_belief=prev_val,
            new_belief=new_result.value,
            status=status,
            winning_rule_id=winning_id,
            overridden_rule_ids=overridden_ids,
            explanation=new_result.reason,
        )
        self.trace.append(step)
        return step

    def run_sequence(self, facts: list[tuple[str, str]]) -> list[RevisionStep]:
        """Apply a sequence of (fact_type, value) updates and return the full trace."""
        for fact_type, value in facts:
            self.apply_fact(fact_type, value)
        return self.trace
