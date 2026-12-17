"""Verdict and rule-ledger presentation for the workbench."""

from __future__ import annotations

from src.reasoner import BeliefRevisionEngine, KnowledgeBase, ReasoningResult, Rule

from .render import escape, fmt_bool
from .settings import KIND_LABELS


def _meta_item(key: str, value: str) -> str:
    """Render one label/value pair in the verdict meta row."""
    return (
        f'<div class="meta"><dt class="meta__key">{escape(key)}</dt>'
        f'<dd class="meta__value">{escape(value)}</dd></div>'
    )


def _match_meta(knowledge_base: KnowledgeBase, taxon: str, rule: Rule) -> str:
    """Describe how a rule matched the current taxon."""
    if rule.kind == "contextual_exception":
        return "Active condition; highest precedence."
    distance = knowledge_base.specificity_distance(taxon, rule.subject)
    if distance == 0:
        return f"Matches {rule.subject} directly."
    if distance is not None:
        hop = "hop" if distance == 1 else "hops"
        return f"Matches via {rule.subject} ({distance} {hop})."
    return "Matched through the taxonomy."


def verdict_context(
    engine: BeliefRevisionEngine,
    result: ReasoningResult | None,
) -> dict[str, str]:
    """Build the conclusion, its reason and the case meta row."""
    entity = escape(engine.entity)
    taxon = escape(engine.taxon)
    conditions = ", ".join(engine.conditions) or "None"
    meta = "".join(
        [
            _meta_item("Type", engine.taxon),
            _meta_item("Conditions", conditions),
        ]
    )

    if result is None:
        return {
            "tone": "verdict--unknown",
            "conclusion": "No belief yet.",
            "reason": "Choose a case or add a bird type to begin.",
            "meta": meta,
        }

    rule = result.winning_rule
    if result.value is None:
        tone = "verdict--unknown"
        conclusion = "No rule applies."
        reason = f"No default or exception covers <strong>{taxon}</strong> for flight."
    elif result.value:
        tone = "verdict--yes"
        conclusion = f"{entity} can fly."
        if rule:
            reason = (
                f"<strong>{escape(rule.id)}</strong> ({escape(rule.subject)}): "
                f"{escape(rule.property)}={fmt_bool(rule.value)}."
            )
        else:
            reason = f"<strong>{taxon}</strong> matches the general flight default."
    else:
        tone = "verdict--no"
        conclusion = f"{entity} cannot fly."

        taxonomic_rule = rule if rule and rule.kind == "exception" else None
        if rule and rule.kind == "contextual_exception":
            baseline = engine.reasoner.query_without_conditions(
                engine.entity,
                engine.taxon,
                engine.prop,
            )
            if (
                baseline.value is False
                and baseline.winning_rule
                and baseline.winning_rule.kind == "exception"
            ):
                taxonomic_rule = baseline.winning_rule

        if taxonomic_rule:
            reason = (
                f"The <strong>{escape(taxonomic_rule.subject)}</strong> exception overrides "
                "the general bird default."
            )
            if engine.conditions:
                reason += " Active temporary conditions do not restore flight."
        elif rule and rule.kind == "contextual_exception":
            reason = "An active temporary condition overrides the general flight default."
        else:
            reason = "The general flight default does not apply to this case."

    return {
        "tone": tone,
        "conclusion": conclusion,
        "reason": reason,
        "meta": meta,
    }


def _evidence_row(
    knowledge_base: KnowledgeBase,
    taxon: str,
    rule: Rule,
    winner: bool,
    overridden_by: str | None,
) -> str:
    """Render one candidate rule as a ledger row."""
    status = "Winner" if winner else f"Overridden by {overridden_by}"
    modifier = "winner" if winner else "overridden"
    kind = escape(KIND_LABELS.get(rule.kind, rule.kind))
    detail = _match_meta(knowledge_base, taxon, rule)
    description = escape(rule.description)
    priority = f"p{rule.priority}"
    return (
        f'<article class="evidence-row evidence-row--{modifier}">'
        f'<span class="evidence-row__id mono">{escape(rule.id)}</span>'
        '<div class="evidence-row__body">'
        f'<p class="evidence-row__formula"><span class="mono">{escape(rule.subject)}</span>'
        f' → {escape(rule.property)} = <strong>{fmt_bool(rule.value)}</strong></p>'
        f'<p class="evidence-row__detail">'
        f'<span class="badge badge--{rule.kind}">{kind}</span>'
        f'<span>{escape(detail)} {description}</span></p>'
        "</div>"
        f'<span class="evidence-row__status">{escape(status)}'
        f'<span class="evidence-row__priority mono">{priority}</span></span>'
        "</article>"
    )


def evidence_context(
    knowledge_base: KnowledgeBase,
    engine: BeliefRevisionEngine,
    result: ReasoningResult | None,
) -> dict[str, str]:
    """Build the winning rule, displaced rules and the formal trace."""
    if result is None or result.winning_rule is None:
        rows = '<p class="empty-note">No rule was evaluated for this case.</p>'
        trace = ""
    else:
        winner = result.winning_rule
        rows = _evidence_row(knowledge_base, engine.taxon, winner, True, None)
        rows += "".join(
            _evidence_row(knowledge_base, engine.taxon, rule, False, winner.id)
            for rule in result.overridden_rules
        )
        trace = escape(result.reason)
    return {"rows": rows, "trace": trace}
