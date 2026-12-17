"""Static UI configuration, labels and asset paths."""

from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
UI_DIR = BASE_DIR / "ui"
TEMPLATES_DIR = UI_DIR / "templates"
CSS_DIR = UI_DIR / "css"
RULES_PATH = BASE_DIR / "data" / "knowledge_base" / "rules.yaml"

CSS_FILES = (
    "tokens.css",
    "base.css",
    "chrome.css",
    "hero.css",
    "ledger.css",
    "reference.css",
    "responsive.css",
)

PROJECT_TITLE = "Commonsense Default Reasoner"
PROJECT_SUBTITLE = "Birds and Exceptions"

DEFAULT_PRESET = "Tweety / Penguin"

PRESETS: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "Tweety / Penguin": ("Tweety", [("taxon", "Bird"), ("taxon", "Penguin")]),
    "Sky / Injured wing → recovery": (
        "Sky",
        [
            ("taxon", "Robin"),
            ("add_condition", "InjuredWing"),
            ("remove_condition", "InjuredWing"),
        ],
    ),
    "Ozzie / Ostrich": ("Ozzie", [("taxon", "Bird"), ("taxon", "Ostrich")]),
    "Pip / Molting": ("Pip", [("taxon", "Eagle"), ("add_condition", "Molting")]),
}

CASE_GUIDE = {
    "Tweety / Penguin": "Default flight, then a penguin exception revises it.",
    "Sky / Injured wing → recovery": "A temporary injury blocks flight, then recovery restores it.",
    "Ozzie / Ostrich": "A flightless taxon overrides the general default.",
    "Pip / Molting": "Molting temporarily overrides flight for an eagle.",
}

STATE_NOTES = {
    "Unknown": "No rule has applied yet.",
    "Assumed_Flying": "The general bird default currently applies.",
    "Confirmed_Flying": "A flight rule is confirmed for this taxon.",
    "Taxonomic_Flightless": "Flightlessness is structural and absorbing for this taxon.",
    "Temporarily_Flightless": "A condition blocks flight now; recovery can restore it.",
}

KIND_LABELS = {
    "default": "Default",
    "exception": "Taxonomic exception",
    "contextual_exception": "Contextual exception",
}

STATUS_LABELS = {
    "INITIAL": "Initial",
    "REVISED": "Revised",
    "CONFIRMED": "Confirmed",
    "UNCHANGED": "Unchanged",
}
