"""Batch runner to prepare dataset, run sample predictions, and export logs/figures."""

from __future__ import annotations

from pathlib import Path

from tabulate import tabulate

from src.reasoner import (
    BeliefRevisionEngine,
    BirdFlightMarkovModel,
    DefaultReasoner,
    KnowledgeBase,
    prepare_dataset,
)
from src.reasoner.visualizer import (
    plot_markov_chain,
    plot_markov_forecast,
    plot_taxonomy,
)

BASE_DIR = Path(__file__).resolve().parent


def main() -> None:
    """Run sample reasoning, revision, Markov outputs, and figure generation."""
    kb = KnowledgeBase.from_yaml(BASE_DIR / "data" / "knowledge_base" / "rules.yaml")
    birds_df = prepare_dataset(BASE_DIR, try_online=True)
    reasoner = DefaultReasoner(kb)
    markov = BirdFlightMarkovModel()

    logs_dir = BASE_DIR / "outputs" / "logs"
    figs_dir = BASE_DIR / "outputs" / "figures"
    logs_dir.mkdir(parents=True, exist_ok=True)
    figs_dir.mkdir(parents=True, exist_ok=True)

    # 1. Sample predictions across representative birds
    samples = [
        ("Robin_1", "Robin", []),
        ("Eagle_1", "Eagle", []),
        ("Owl_1", "Owl", []),
        ("Tweety_Penguin", "Penguin", []),
        ("Ozzie_Ostrich", "Ostrich", []),
        ("Kiwi_1", "Kiwi", []),
        ("Sky_Injured", "Robin", ["InjuredWing"]),
        ("Pip_Molting", "Eagle", ["Molting"]),
    ]
    pred_rows = []
    for entity, taxon, conds in samples:
        res = reasoner.query(entity, taxon, "flies", conds)
        pred_rows.append([entity, taxon, ", ".join(conds) or "-", res.value, res.reason])

    # 2. Belief revision traces
    tweety = BeliefRevisionEngine(kb, entity="Tweety")
    tweety.run_sequence([("taxon", "Bird"), ("taxon", "Penguin")])

    sky = BeliefRevisionEngine(kb, entity="Sky")
    sky.run_sequence([
        ("taxon", "Robin"),
        ("add_condition", "InjuredWing"),
        ("remove_condition", "InjuredWing"),
    ])

    trace_rows = [
        [s.step, s.fact_added, s.previous_belief, s.new_belief, s.status, s.winning_rule_id, s.overridden_rule_ids]
        for s in (tweety.trace + sky.trace)
    ]

    report_text = "\n".join([
        f"Knowledge Base Rules Loaded: {kb.rule_count()}",
        f"Wikidata Bird Records Loaded: {len(birds_df)}",
        "",
        "=== SAMPLE PREDICTIONS ===",
        tabulate(pred_rows, headers=["Entity", "Taxon", "Conditions", "Can Fly?", "Justification"], tablefmt="github"),
        "",
        "=== BELIEF REVISION & EXCEPTION TRACES ===",
        tabulate(trace_rows, headers=["Step", "Fact", "Prev", "New", "Status", "Rule", "Overridden"], tablefmt="github"),
        "",
        "=== MARKOV TRANSITION MATRIX ===",
        tabulate(markov.transition_table(), headers="keys", tablefmt="github", floatfmt=".2f"),
    ])

    (logs_dir / "sample_predictions_and_traces.txt").write_text(report_text, encoding="utf-8")
    markov.transition_table().to_csv(logs_dir / "markov_transition_table.csv")

    # 3. Export figures for report
    plot_taxonomy(kb, save_path=figs_dir / "taxonomy_graph.png")
    plot_markov_chain(markov, save_path=figs_dir / "markov_chain.png")
    traj = markov.step_trajectory("Assumed_Flying", max_steps=6)
    plot_markov_forecast(traj, save_path=figs_dir / "markov_forecast.png")

    print(report_text)


if __name__ == "__main__":
    main()
