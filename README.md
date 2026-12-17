<div align="center">

# Commonsense Default Reasoner: Birds and Exceptions

A Python workbench for non-monotonic reasoning over bird taxonomy — defaults, exceptions, belief revision, and Markov belief states, with every answer explained.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Open_App-D9A441?style=for-the-badge&logo=streamlit&logoColor=0C1216)](https://common-sense-default-reasoner.streamlit.app/) [![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](#quick-start) [![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](#live-demo) [![Rules](https://img.shields.io/badge/Rules-24-D9A441?style=for-the-badge)](#knowledge-base--data) [![Tests](https://img.shields.io/badge/Tests-33%2F33_passed-1E5B45?style=for-the-badge&logo=pytest&logoColor=white)](#quick-start) [![Birds](https://img.shields.io/badge/Birds-134_cached-3F6F97?style=for-the-badge)](#knowledge-base--data) [![Markov](https://img.shields.io/badge/Markov-5_states-9C4138?style=for-the-badge)](#how-it-works)

</div>

---

## Overview

Most reasoning systems assume knowledge only grows. Commonsense reasoning doesn't work that way: birds typically fly, until you learn the bird is a penguin, or that its wing is injured, or that it has recovered.

This project models that behaviour directly. It reads a small knowledge base of defaults and exceptions, applies the most specific rule that matches, records how each new fact changes the current belief, and tracks how beliefs move between states over time.

## Preview

![The workbench showing the Tweety / Penguin verdict, belief state, rule ledger, and revision log](outputs/screenshots/01_default_penguin_verdict.png)

## Features

- **Defaults and exceptions** — 24 rules stored in readable YAML: 15 defaults, 5 taxonomic exceptions, and 4 contextual exceptions.
- **Specificity-first resolution** — active conditions outrank taxonomy, then the nearest taxon wins; conflicting equal-rank rules raise an error instead of guessing.
- **Explainable belief revision** — every incoming fact logs the previous belief, the new belief, the winning rule, and the overridden rules.
- **Markov belief states** — verdicts map to `Unknown`, `Assumed_Flying`, `Confirmed_Flying`, `Taxonomic_Flightless`, and `Temporarily_Flightless`, with a transition matrix and multi-step forecast.
- **Offline and reproducible** — 134 birds cached from Wikidata; no API key or internet connection is needed at runtime.

## Live Demo

**Open the app:** https://common-sense-default-reasoner.streamlit.app/

| Case | What it demonstrates |
|---|---|
| **Tweety / Penguin** | The bird default says *flies*; the Penguin exception `E02` overrides it to *false* and records `R01` as overridden. |
| **Sky / Injured wing → recovery** | An injury blocks flight (`C01`), then recovery restores the original default (`R01`). |
| **Ozzie / Ostrich** | A flightless taxon overrides the general bird default. |
| **Pip / Molting** | A temporary condition defeats the default without changing the taxon. |

## Quick Start

Requires Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

```powershell
python main.py   # regenerate logs and figures
pytest -q        # run the 33-test suite
```

`requirements.txt` lists direct dependencies; install from `requirements.lock.txt` for exact pinned versions.

## How It Works

1. **Load** — `data/knowledge_base/rules.yaml` defines a taxonomy and a set of rules.
2. **Rank** — the reasoner collects every matching rule and orders candidates: active contextual exceptions first, then taxonomic rules by hop distance, with exceptions beating defaults at the same taxon.
3. **Revise** — `BeliefRevisionEngine` applies facts one at a time and records a trace of how the belief changed.
4. **Project** — `BirdFlightMarkovModel` maps each verdict and its context to a belief state and estimates how beliefs shift over later steps.

A rule is just data:

```yaml
- id: C01
  subject: InjuredWing
  property: flies
  value: false
  kind: contextual_exception
  priority: 10
  description: "A bird with an injured wing temporarily cannot fly."
```

## Knowledge Base & Data

| Item | Value |
|---|---|
| Taxonomy | 20 concepts, 19 edges |
| Rules | 24 total: 15 defaults, 5 taxonomic exceptions, 4 contextual exceptions |
| Properties | 14 inferred properties (e.g. `flies`, `has_feathers`, `swims`, `nocturnal`) |
| Dataset | 134 unique birds from Wikidata: 129 flying, 5 flightless |
| Markov states | 5, with a row-stochastic transition matrix |

Raw data lives in `data/raw/wikidata_birds.json`; the cleaned dataset is `data/processed/birds_dataset.csv`. Running `python main.py` refreshes from Wikidata when online and falls back to the cached files otherwise.

## Project Structure

| Path | Purpose |
|---|---|
| `app.py` | Streamlit entry point |
| `main.py` | Batch runner that generates logs and figures |
| `ui/` | Workbench layer: controls, rendering, HTML templates, CSS |
| `src/reasoner/` | Knowledge base, default reasoner, belief revision, Markov model, Wikidata loader, visualizer |
| `data/` | Rules in YAML plus cached raw and processed bird data |
| `tests/` | 33 `pytest` tests covering reasoning, revision, knowledge base, Markov model, and UI |
| `outputs/` | Generated logs, figures, and workbench screenshots |

## Tech Stack

Python · Streamlit · NetworkX · NumPy · pandas · PyYAML · pytest · matplotlib
