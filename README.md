# Commonsense Default Reasoner: Birds and Exceptions (`KRR-A38`)

**Student:** Awais Ahmad (Registration No: `17007`)  
**Course:** Knowledge Representation and Reasoning (BS AI — 5th Semester)

## Overview
A non-monotonic commonsense reasoning system built in Python that models bird taxonomy from **Wikidata**, applies **24 rules** (15 defaults, 5 taxonomic exceptions, and 4 contextual exceptions), performs **AGM-inspired belief revision** when new facts arrive, and models belief-state dynamics using a **5-state Markov model**.

## Setup
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.lock.txt
```

`requirements.txt` lists direct dependencies; regenerate `requirements.lock.txt` when it changes.

## Usage
- **Run Streamlit Web UI (Live Demo):**
  ```powershell
  streamlit run app.py
  ```
- **Generate Batch Outputs, Logs & Report Figures:**
  ```powershell
  python main.py
  ```
- **Run Test Suite:**
  ```powershell
  pytest -v
  ```

## Project Structure
- `data/knowledge_base/rules.yaml` — Bird taxonomy & 24 commonsense default/exception rules
- `data/raw/wikidata_birds.json`, `data/processed/birds_dataset.csv` — Cached offline Wikidata bird data
- `src/reasoner/` — Core modules (`wikidata_loader.py`, `knowledge_base.py`, `default_reasoner.py`, `belief_revision.py`, `markov_model.py`, `visualizer.py`)
- `app.py` — Streamlit entry point
- `ui/` — Presentation package for the reasoning workbench: case rail, Reasoning / Properties / Reference / Guide tabs, verdict, belief-state strip, rule ledger, revision log, ordered `css/` modules and HTML templates
- `main.py` — Batch runner exporting logs (`outputs/logs/`) and figures (`outputs/figures/`)
- `tests/` — `pytest` unit, integration, and regression tests
- `docs/` — Dataset preparation guide and final project report
- `presentation/` — Final presentation deck (PPTX and PDF)
- `outputs/` — Generated logs, figures, and workbench screenshots

## Streamlit Deployment
The app runs fully offline from the cached dataset and needs no secrets.

1. Push the repository to GitHub.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
3. Create a new app with:
   - Repository: `awais-dev-ai/common-sense-default-reasoner`
   - Branch: `main`
   - Main file path: `app.py`
4. Streamlit installs the dependencies from `requirements.txt` and starts the workbench.
