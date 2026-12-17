"""Non-monotonic default reasoner with specificity and contextual exception resolution."""

from __future__ import annotations

from dataclasses import dataclass

from .knowledge_base import KnowledgeBase, Rule


@dataclass(frozen=True)
class ReasoningResult:
    """Outcome of querying a property for an entity."""

    entity: str
    property: str
    value: bool | None
    winning_rule: Rule | None
    overridden_rules: list[Rule]
    reason: str


class DefaultReasoner:
    """Evaluates commonsense defaults and resolves taxonomic/contextual exceptions."""

    def __init__(self, kb: KnowledgeBase) -> None:
        """Bind the reasoner to a validated knowledge base."""
        self.kb = kb

    def query(
        self,
        entity: str,
        taxon: str,
        prop: str = "flies",
        conditions: list[str] | None = None,
    ) -> ReasoningResult:
        """Infer a property value using specificity-first non-monotonic inheritance."""
        active_conditions = set(conditions or [])
        candidates: list[tuple[tuple[int, int, int], Rule]] = []

        ancestors = self.kb.ancestors(taxon)
        ancestor_dist = {anc: idx for idx, anc in enumerate(ancestors)}

        for rule in self.kb.rules:
            if rule.property != prop:
                continue

            if rule.kind == "contextual_exception" and rule.subject in active_conditions:
                # Contextual exceptions have highest precedence (tier 0).
                rank = (0, 0, -rule.priority)
                candidates.append((rank, rule))
            elif rule.subject in ancestor_dist:
                # Taxonomic rules ranked by hop distance (smaller = more specific), then exception > default.
                dist = ancestor_dist[rule.subject]
                kind_rank = 0 if rule.kind == "exception" else 1
                rank = (1, dist, kind_rank)
                candidates.append((rank, rule))

        if not candidates:
            return ReasoningResult(
                entity=entity,
                property=prop,
                value=None,
                winning_rule=None,
                overridden_rules=[],
                reason=f"No rule found for '{prop}' on taxon '{taxon}'.",
            )

        candidates.sort(key=lambda item: item[0])
        first_rank = candidates[0][0]
        tied = [rule for rank, rule in candidates if rank == first_rank]
        if len({rule.value for rule in tied}) > 1:
            tied_ids = ", ".join(rule.id for rule in tied)
            raise ValueError(f"Contradictory equal-specificity rules for '{prop}': [{tied_ids}].")

        winning = candidates[0][1]
        overridden = [rule for _, rule in candidates[1:] if rule.value != winning.value]

        reason = f"{winning.id} ({winning.subject} => {prop}={winning.value})"
        if overridden:
            overridden_ids = ", ".join(r.id for r in overridden)
            reason += f" overrides [{overridden_ids}]"

        return ReasoningResult(
            entity=entity,
            property=prop,
            value=winning.value,
            winning_rule=winning,
            overridden_rules=overridden,
            reason=reason,
        )

    def query_without_conditions(
        self,
        entity: str,
        taxon: str,
        prop: str = "flies",
    ) -> ReasoningResult:
        """Infer a property with no active contextual exceptions."""
        return self.query(entity, taxon, prop, conditions=[])

    def infer_all_properties(
        self,
        entity: str,
        taxon: str,
        conditions: list[str] | None = None,
    ) -> dict[str, ReasoningResult]:
        """Infer all properties known in the KB for the given entity."""
        props = sorted({r.property for r in self.kb.rules})
        return {p: self.query(entity, taxon, p, conditions) for p in props}
