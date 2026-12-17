"""Markov state-transition model for bird flight belief states."""

from __future__ import annotations

import numpy as np
import pandas as pd

STATES = [
    "Unknown",
    "Assumed_Flying",
    "Confirmed_Flying",
    "Taxonomic_Flightless",
    "Temporarily_Flightless",
]

# Domain-calibrated transition probability matrix P[i, j] = P(S_j | S_i).
# Each row sums strictly to 1.0.
DEFAULT_TRANSITION_MATRIX = np.array(
    [
        # Unknown -> [Unknown, Assumed_Flying, Confirmed_Flying, Taxonomic_Flightless, Temporarily_Flightless]
        [0.05, 0.70, 0.05, 0.12, 0.08],
        # Assumed_Flying ->
        [0.00, 0.15, 0.65, 0.12, 0.08],
        # Confirmed_Flying ->
        [0.00, 0.00, 0.90, 0.00, 0.10],
        # Taxonomic_Flightless (absorbing state: Penguins, Ostriches, Emus, Kiwis) ->
        [0.00, 0.00, 0.00, 1.00, 0.00],
        # Temporarily_Flightless (injured / molting / hatchling can recover) ->
        [0.00, 0.10, 0.60, 0.00, 0.30],
    ],
    dtype=float,
)


class BirdFlightMarkovModel:
    """Discrete-time Markov chain modeling belief-state transitions."""

    def __init__(
        self,
        states: list[str] | None = None,
        matrix: np.ndarray | None = None,
    ) -> None:
        """Initialize and validate a transition model."""
        self.states = states or list(STATES)
        self.matrix = np.array(matrix if matrix is not None else DEFAULT_TRANSITION_MATRIX, dtype=float)
        self._validate()

    def _validate(self) -> None:
        """Validate matrix shape, non-negativity, and stochastic rows."""
        n = len(self.states)
        if self.matrix.shape != (n, n):
            raise ValueError(f"Transition matrix must be {n}x{n}, got {self.matrix.shape}.")
        if np.any(self.matrix < 0):
            raise ValueError("Transition probabilities must be non-negative.")
        row_sums = self.matrix.sum(axis=1)
        if not np.allclose(row_sums, 1.0, atol=1e-6):
            raise ValueError(f"Each row must sum to 1.0, got {row_sums}.")

    def transition_table(self) -> pd.DataFrame:
        """Return the transition matrix as a labeled DataFrame."""
        return pd.DataFrame(self.matrix, index=self.states, columns=self.states)

    def predict_distribution(self, initial_state: str, steps: int = 1) -> pd.Series:
        """Compute state probability distribution after n steps: pi_n = pi_0 * P^n."""
        if initial_state not in self.states:
            raise ValueError(f"Unknown state: {initial_state}")
        if steps < 0:
            raise ValueError("steps must be >= 0")

        pi_0 = np.zeros(len(self.states), dtype=float)
        pi_0[self.states.index(initial_state)] = 1.0
        p_n = np.linalg.matrix_power(self.matrix, steps)
        pi_n = pi_0 @ p_n
        return pd.Series(pi_n, index=self.states, name=f"step_{steps}")

    def step_trajectory(self, initial_state: str, max_steps: int = 8) -> pd.DataFrame:
        """Return state probability distributions from step 0 through max_steps."""
        rows = [self.predict_distribution(initial_state, s) for s in range(max_steps + 1)]
        df = pd.DataFrame(rows)
        df.index = list(range(max_steps + 1))
        df.index.name = "Step"
        return df

    @staticmethod
    def map_reasoning_to_state(
        flies: bool | None,
        conditions: list[str] | None = None,
        is_taxonomic_exception: bool = False,
        confirmed: bool = False,
    ) -> str:
        """Map a reasoner output to the corresponding Markov belief state."""
        if flies is None:
            return "Unknown"
        if not flies:
            if is_taxonomic_exception:
                return "Taxonomic_Flightless"
            return "Temporarily_Flightless"
        return "Confirmed_Flying" if confirmed else "Assumed_Flying"
