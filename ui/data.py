"""Cached application resources."""

from __future__ import annotations

from typing import Any

import streamlit as st

from src.reasoner import BirdFlightMarkovModel, KnowledgeBase, load_cached_dataset

from .settings import BASE_DIR, RULES_PATH


@st.cache_resource
def load_resources() -> tuple[KnowledgeBase, Any, BirdFlightMarkovModel]:
    """Load the knowledge base, offline Wikidata snapshot and Markov model once."""
    kb = KnowledgeBase.from_yaml(RULES_PATH)
    birds_df = load_cached_dataset(BASE_DIR)
    return kb, birds_df, BirdFlightMarkovModel()
