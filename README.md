# Commonsense Default Reasoner: Birds and Exceptions

**KRR-A38 · Final Project**  
Awais Ahmad · Reg. No. 17007 · BS Artificial Intelligence (5th Semester)  
City University, Peshawar

<a href="https://common-sense-default-reasoner.streamlit.app/">
  <img src="https://img.shields.io/badge/Live_Demo-Open_App-D9A441?style=for-the-badge&logo=streamlit&logoColor=0C1216" alt="Open the live Streamlit demo">
</a>

A non-monotonic commonsense reasoning system built in Python. It models bird taxonomy from **Wikidata**, applies **24 default and exception rules**, revises beliefs when new facts arrive, and tracks belief dynamics with a **5-state Markov model**. Every verdict comes with the winning rule and the rules it overrode.

<table>
  <tr>
    <td align="center"><img src="https://img.shields.io/badge/Rules-24-D9A441?style=for-the-badge&logoColor=0C1216" alt="24 rules"></td>
    <td align="center"><img src="https://img.shields.io/badge/Tests-33%2F33_passed-1E5B45?style=for-the-badge&logo=pytest&logoColor=white" alt="33 of 33 tests passed"></td>
    <td align="center"><img src="https://img.shields.io/badge/Birds-134_cached-3F6F97?style=for-the-badge&logoColor=white" alt="134 birds cached"></td>
    <td align="center"><img src="https://img.shields.io/badge/Markov_states-5-9C4138?style=for-the-badge&logoColor=white" alt="5 Markov states"></td>
  </tr>
</table>

## Live Demo

**Try it here:** https://common-sense-default-reasoner.streamlit.app/

| Case | What to look for |
|---|---|
| **Tweety / Penguin** | Bird default says *flies*; Penguin exception E02 overrides it to *false* and records R01 as overridden. |
| **Sky / Injured wing → recovery** | Injury blocks flight, then recovery restores the original default. |
| **Pip / Molting** | A temporary condition defeats the default without changing the taxon. |

## What It Does

- **Defaults and exceptions** — 15 defaults, 5 taxonomic exceptions, and 4 contextual exceptions in a readable YAML knowledge base.
- **Specificity-first reasoning** — ranks rules by tier, hop distance, and kind; equal-rank conflicts raise an error instead of guessing.
- **Belief revision** — logs every incoming fact with the previous belief, new belief, winning rule, and overridden rules.
- **Markov belief states** — `Unknown`, `Assumed_Flying`, `Confirmed_Flying`, `Taxonomic_Flightless`, and `Temporarily_Flightless`.

## Quick Start

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.lock.txt
streamlit run app.py
```

```powershell
python main.py   # regenerate logs and figures
pytest -q        # run the 33-test suite
```

`requirements.txt` lists direct dependencies. The app runs offline from the cached Wikidata snapshot and needs no secrets.

## Project Structure

| Path | Purpose |
|---|---|
| `app.py`, `ui/` | Streamlit workbench and presentation layer |
| `src/reasoner/` | Knowledge base, default reasoner, belief revision, Markov model, loader, visualizer |
| `data/` | 24 rules in YAML plus cached raw and processed Wikidata bird data |
| `tests/` | `pytest` suite covering reasoning, revision, knowledge base, Markov model, and UI |
| `outputs/` | Generated logs, figures, and workbench screenshots |
| `docs/` | Dataset preparation guide and final report |
| `presentation/` | Final presentation deck (PPTX and PDF) |

## Deliverables

- **Report:** [docs/KRR_A38_Awais_Ahmad_Report.docx](docs/KRR_A38_Awais_Ahmad_Report.docx)
- **Presentation:** [PPTX](presentation/KRR_A38_Awais_Ahmad_Presentation.pptx) · [PDF](presentation/KRR_A38_Awais_Ahmad_Presentation.pdf)
- **Dataset guide:** [docs/dataset_preparation.md](docs/dataset_preparation.md)
- **Sample predictions:** [outputs/logs/sample_predictions_and_traces.txt](outputs/logs/sample_predictions_and_traces.txt)
- **Live app:** https://common-sense-default-reasoner.streamlit.app/

**Built with:** Python · Streamlit · NetworkX · NumPy · pandas · PyYAML · matplotlib
