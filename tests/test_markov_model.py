"""Tests for the BirdFlightMarkovModel states, transitions, and forecasts."""

import numpy as np
import pytest

from src.reasoner import BirdFlightMarkovModel


def test_transition_matrix_rows_sum_to_one() -> None:
    model = BirdFlightMarkovModel()
    row_sums = model.matrix.sum(axis=1)
    assert np.allclose(row_sums, 1.0, atol=1e-6)


def test_taxonomic_flightless_is_absorbing_state() -> None:
    model = BirdFlightMarkovModel()
    dist = model.predict_distribution("Taxonomic_Flightless", steps=5)
    assert np.isclose(dist["Taxonomic_Flightless"], 1.0)


def test_temporarily_flightless_has_recovery_probability() -> None:
    model = BirdFlightMarkovModel()
    dist = model.predict_distribution("Temporarily_Flightless", steps=3)
    assert dist["Confirmed_Flying"] > 0.5
    assert np.isclose(dist.sum(), 1.0)


def test_invalid_state_raises_value_error() -> None:
    model = BirdFlightMarkovModel()
    with pytest.raises(ValueError):
        model.predict_distribution("NonExistentState", steps=1)


def test_taxonomic_flightless_outranks_temporary_conditions() -> None:
    state = BirdFlightMarkovModel.map_reasoning_to_state(
        flies=False,
        conditions=["InjuredWing"],
        is_taxonomic_exception=True,
    )
    assert state == "Taxonomic_Flightless"


def test_temporary_condition_maps_to_temporary_flightless() -> None:
    state = BirdFlightMarkovModel.map_reasoning_to_state(
        flies=False,
        conditions=["InjuredWing"],
        is_taxonomic_exception=False,
    )
    assert state == "Temporarily_Flightless"


def test_confirmed_flying_maps_to_confirmed_state() -> None:
    state = BirdFlightMarkovModel.map_reasoning_to_state(flies=True, confirmed=True)
    assert state == "Confirmed_Flying"


def test_unflying_unknown_does_not_use_conditions_or_exception() -> None:
    state = BirdFlightMarkovModel.map_reasoning_to_state(
        flies=None,
        conditions=["InjuredWing"],
        is_taxonomic_exception=True,
    )
    assert state == "Unknown"
