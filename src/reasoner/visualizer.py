"""Clean matplotlib visualizers for taxonomy, Markov chains, and forecasts."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from matplotlib.figure import Figure

from .knowledge_base import KnowledgeBase
from .markov_model import BirdFlightMarkovModel


def plot_taxonomy(kb: KnowledgeBase, save_path: Path | None = None) -> Figure:
    """Render the bird taxonomy hierarchy with flightless exceptions highlighted."""
    fig, ax = plt.subplots(figsize=(10, 6))
    pos = nx.spring_layout(kb.graph, seed=42, k=1.1)

    flightless = {"FlightlessBird", "Penguin", "EmperorPenguin", "Ostrich", "Emu", "Kiwi"}
    node_colors = [
        "#E57373" if n in flightless else ("#90CAF9" if n in {"Bird", "Animal"} else "#81C784")
        for n in kb.graph.nodes
    ]

    nx.draw_networkx(
        kb.graph,
        pos=pos,
        ax=ax,
        with_labels=True,
        node_color=node_colors,
        node_size=1400,
        font_size=8,
        font_weight="bold",
        arrows=True,
        edge_color="#607D8B",
        alpha=0.92,
    )
    ax.set_title("Bird Taxonomy & Flightless Exceptions (Red = Flightless)", fontsize=12, fontweight="bold")
    ax.axis("off")
    fig.tight_layout()

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=180, bbox_inches="tight")
    return fig


def plot_markov_chain(model: BirdFlightMarkovModel, save_path: Path | None = None) -> Figure:
    """Render the Markov state-transition graph with non-zero transition probabilities."""
    g = nx.DiGraph()
    for i, src in enumerate(model.states):
        for j, dst in enumerate(model.states):
            prob = float(model.matrix[i, j])
            if prob > 0:
                g.add_edge(src, dst, weight=prob)

    fig, ax = plt.subplots(figsize=(9, 5.5))
    pos = nx.circular_layout(g)
    nx.draw_networkx_nodes(g, pos, ax=ax, node_color="#BBDEFB", node_size=2200, edgecolors="#1565C0")
    nx.draw_networkx_labels(g, pos, ax=ax, font_size=8, font_weight="bold")
    nx.draw_networkx_edges(
        g, pos, ax=ax, arrows=True, connectionstyle="arc3,rad=0.12", edge_color="#455A64"
    )
    edge_labels = {(u, v): f"{d['weight']:.2f}" for u, v, d in g.edges(data=True) if u != v}
    nx.draw_networkx_edge_labels(g, pos, edge_labels=edge_labels, ax=ax, font_size=7.5)

    ax.set_title("Markov Belief State-Transition Diagram", fontsize=12, fontweight="bold")
    ax.axis("off")
    fig.tight_layout()

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=180, bbox_inches="tight")
    return fig


def plot_markov_forecast(trajectory_df: pd.DataFrame, save_path: Path | None = None) -> Figure:
    """Plot n-step state probability trajectories over discrete steps."""
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for col in trajectory_df.columns:
        ax.plot(trajectory_df.index, trajectory_df[col], marker="o", linewidth=2, label=col)

    ax.set_title("Markov n-Step State Probability Forecast", fontsize=12, fontweight="bold")
    ax.set_xlabel("Step (n)")
    ax.set_ylabel("Probability")
    ax.set_ylim(-0.05, 1.05)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=180, bbox_inches="tight")
    return fig
