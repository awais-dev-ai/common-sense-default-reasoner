"""Wikidata SPARQL loader and offline snapshot manager for bird taxonomy."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import requests

WIKIDATA_ENDPOINT = "https://query.wikidata.org/sparql"

SPARQL_QUERY = """
SELECT ?species ?speciesLabel ?taxonName ?parentTaxon ?parentTaxonLabel WHERE {
  VALUES ?parentTaxon {
    wd:Q25341    # Passeriformes
    wd:Q29564928 # Cygnus (Swans)
    wd:Q214264   # Anas (Ducks)
    wd:Q28753    # Passer (Sparrows)
    wd:Q375716   # Tyto (Barn Owls)
    wd:Q30085    # Aquila (Eagles)
    wd:Q43489    # Falco (Falcons)
    wd:Q609432   # Pygoscelis (Penguins)
    wd:Q9147     # Spheniscidae (Penguins)
    wd:Q2576337  # Struthio (Ostriches)
    wd:Q858264   # Dromaius (Emus)
    wd:Q43642    # Apteryx (Kiwis)
  }
  ?species wdt:P171 ?parentTaxon;
           wdt:P225 ?taxonName;
           wdt:P105 wd:Q7432.
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
ORDER BY ?taxonName ?species
LIMIT 120
""".strip()

# Curated Wikidata-sourced fallback snapshot (real QIDs & taxonomy) for offline reproducibility.
FALLBACK_WIKIDATA_BIRDS: list[dict[str, Any]] = [
    {"qid": "Q5113", "label": "Bird", "taxon_name": "Aves", "parent_label": "Animal", "category": "Bird", "typical_flies": True},
    {"qid": "Q25334", "label": "Robin", "taxon_name": "Erithacus rubecula", "parent_label": "Songbird", "category": "Songbird", "typical_flies": True},
    {"qid": "Q14683", "label": "House Sparrow", "taxon_name": "Passer domesticus", "parent_label": "Songbird", "category": "Songbird", "typical_flies": True},
    {"qid": "Q25393", "label": "Common Nightingale", "taxon_name": "Luscinia megarhynchos", "parent_label": "Songbird", "category": "Songbird", "typical_flies": True},
    {"qid": "Q41181", "label": "Golden Eagle", "taxon_name": "Aquila chrysaetos", "parent_label": "Raptor", "category": "Raptor", "typical_flies": True},
    {"qid": "Q30535", "label": "Peregrine Falcon", "taxon_name": "Falco peregrinus", "parent_label": "Raptor", "category": "Raptor", "typical_flies": True},
    {"qid": "Q25317", "label": "Barn Owl", "taxon_name": "Tyto alba", "parent_label": "Owl", "category": "Owl", "typical_flies": True},
    {"qid": "Q25348", "label": "Mallard", "taxon_name": "Anas platyrhynchos", "parent_label": "Waterfowl", "category": "Waterfowl", "typical_flies": True},
    {"qid": "Q25402", "label": "Mute Swan", "taxon_name": "Cygnus olor", "parent_label": "Waterfowl", "category": "Waterfowl", "typical_flies": True},
    {"qid": "Q25882", "label": "Greylag Goose", "taxon_name": "Anser anser", "parent_label": "Waterfowl", "category": "Waterfowl", "typical_flies": True},
    {"qid": "Q161829", "label": "Emperor Penguin", "taxon_name": "Aptenodytes forsteri", "parent_label": "Penguin", "category": "Penguin", "typical_flies": False},
    {"qid": "Q187958", "label": "Adelie Penguin", "taxon_name": "Pygoscelis adeliae", "parent_label": "Penguin", "category": "Penguin", "typical_flies": False},
    {"qid": "Q17592", "label": "Common Ostrich", "taxon_name": "Struthio camelus", "parent_label": "Ostrich", "category": "Ostrich", "typical_flies": False},
    {"qid": "Q25396", "label": "Emu", "taxon_name": "Dromaius novaehollandiae", "parent_label": "Emu", "category": "Emu", "typical_flies": False},
    {"qid": "Q667778", "label": "Southern Brown Kiwi", "taxon_name": "Apteryx australis", "parent_label": "Kiwi", "category": "Kiwi", "typical_flies": False},
]


def _classify_bird(label: str, parent_label: str) -> tuple[str, bool]:
    """Map a Wikidata bird label/parent to a KB category and typical flight status."""
    text = f"{label} {parent_label}".lower()
    if "penguin" in text or "sphenisc" in text:
        return "Penguin", False
    if "ostrich" in text or "struthio" in text:
        return "Ostrich", False
    if "emu" in text or "dromaius" in text:
        return "Emu", False
    if "kiwi" in text or "apteryx" in text:
        return "Kiwi", False
    if "owl" in text or "tyto" in text or "strig" in text:
        return "Owl", True
    if any(k in text for k in ("eagle", "hawk", "falcon", "accipitr")):
        return "Raptor", True
    if any(k in text for k in ("duck", "swan", "goose", "anatidae")):
        return "Waterfowl", True
    if any(k in text for k in ("sparrow", "robin", "nightingale", "passer")):
        return "Songbird", True
    return "Bird", True


def fetch_wikidata_birds(timeout: int = 25) -> list[dict[str, Any]]:
    """Fetch bird taxonomy rows from Wikidata SPARQL; return empty list on failure."""
    headers = {"Accept": "application/sparql-results+json", "User-Agent": "KRR-Default-Reasoner/1.0"}
    try:
        resp = requests.get(WIKIDATA_ENDPOINT, params={"query": SPARQL_QUERY}, headers=headers, timeout=timeout)
        resp.raise_for_status()
        bindings = resp.json().get("results", {}).get("bindings", [])
    except Exception:
        return []

    records: list[dict[str, Any]] = []
    for row in bindings:
        qid = row["species"]["value"].rsplit("/", 1)[-1]
        label = row.get("speciesLabel", {}).get("value", qid)
        if label.startswith("Q") and label[1:].isdigit():
            continue
        taxon_name = row.get("taxonName", {}).get("value", label)
        parent_label = row.get("parentTaxonLabel", {}).get("value", "Bird")
        category, flies = _classify_bird(label, parent_label)
        records.append({
            "qid": qid,
            "label": label,
            "taxon_name": taxon_name,
            "parent_label": parent_label,
            "category": category,
            "typical_flies": flies,
        })
    return records


def load_cached_dataset(base_dir: Path) -> pd.DataFrame:
    """Read cached bird facts without modifying repository data artifacts."""
    processed_path = base_dir / "data" / "processed" / "birds_dataset.csv"
    raw_path = base_dir / "data" / "raw" / "wikidata_birds.json"
    required_columns = {"qid", "label", "taxon_name", "parent_label", "category", "typical_flies"}

    if processed_path.exists():
        df = pd.read_csv(processed_path)
    else:
        if raw_path.exists():
            records = json.loads(raw_path.read_text(encoding="utf-8"))
        else:
            records = FALLBACK_WIKIDATA_BIRDS
        df = pd.DataFrame(records)

    missing_columns = required_columns.difference(df.columns)
    if missing_columns:
        raise ValueError(f"Cached bird dataset is missing columns: {sorted(missing_columns)}.")
    return df.drop_duplicates(subset=["qid"], keep="first").reset_index(drop=True)


def prepare_dataset(base_dir: Path, try_online: bool = False) -> pd.DataFrame:
    """Load Wikidata bird facts (online or cached fallback) and save raw/processed artifacts."""
    raw_path = base_dir / "data" / "raw" / "wikidata_birds.json"
    processed_path = base_dir / "data" / "processed" / "birds_dataset.csv"

    records: list[dict[str, Any]] = []
    if try_online:
        live_records = fetch_wikidata_birds()
        if live_records:
            # Ensure key flightless/representative species from Wikidata are always included.
            records = FALLBACK_WIKIDATA_BIRDS + live_records

    if not records and raw_path.exists():
        records = json.loads(raw_path.read_text(encoding="utf-8"))

    if not records:
        records = FALLBACK_WIKIDATA_BIRDS

    raw_path.parent.mkdir(parents=True, exist_ok=True)
    processed_path.parent.mkdir(parents=True, exist_ok=True)

    raw_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    df = pd.DataFrame(records).drop_duplicates(subset=["qid"]).reset_index(drop=True)
    df.to_csv(processed_path, index=False)
    return df
