"""Markov belief-state presentation for the workbench."""

from __future__ import annotations

from src.reasoner import BirdFlightMarkovModel

from .render import escape, pretty_state
from .settings import STATE_NOTES


def state_context(markov: BirdFlightMarkovModel, state: str) -> dict[str, str]:
    """Build the five-state track with the current belief state highlighted."""
    chips: list[str] = []
    for name in markov.states:
        modifier = "current" if name == state else "idle"
        chips.append(f'<span class="state-chip state-chip--{modifier}">{escape(pretty_state(name))}</span>')
    return {
        "chips": "".join(chips),
        "note": escape(STATE_NOTES.get(state, "")),
    }
