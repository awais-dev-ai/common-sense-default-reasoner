# Dataset Preparation: Wikidata Bird Species & Taxonomy (`KRR-A38`)

**Student:** Awais Ahmad (Reg No: `17007`)  
**Source:** Wikidata Query Service (`https://query.wikidata.org/sparql`)  
**Loader Module:** `src/reasoner/wikidata_loader.py`

---

## 1. Data Source & Extraction Strategy

To build a commonsense knowledge base grounded in real-world biological taxonomy, bird **species** are extracted from **Wikidata** using SPARQL.

Instead of an unbounded transitive query (`wdt:P171+ wd:Q5113`), which frequently hits Wikidata's query timeout on large clades, the pipeline uses a **bounded 1-hop `VALUES ?parentTaxon` query** across representative flying and flightless bird clades:
- **Flying clades:** Passeriformes (`wd:Q25341`), Swans (`wd:Q29564928`), Ducks (`wd:Q214264`), Sparrows (`wd:Q28753`), Barn Owls (`wd:Q375716`), Eagles (`wd:Q30085`), Falcons (`wd:Q43489`).
- **Flightless exception clades:** Penguins (`wd:Q609432`, `wd:Q9147`), Ostriches (`wd:Q2576337`), Emus (`wd:Q858264`), Kiwis (`wd:Q43642`).

### SPARQL Query Used
```sparql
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
```

---

## 2. Cleaning & Normalization Pipeline

1. **Unlabeled Entity Filtering:** Records whose English label falls back to a raw Wikidata identifier (e.g., `Q123456`) are discarded in `fetch_wikidata_birds()`.
2. **Core Reference Merge:** Live SPARQL results are merged with 15 curated Wikidata reference taxa (`FALLBACK_WIKIDATA_BIRDS`) to guarantee coverage of all benchmark categories (e.g., *Robin*, *Eagle*, *Owl*, *Emperor Penguin*, *Common Ostrich*, *Emu*, *Kiwi*).
3. **Taxonomic Category Mapping:** `_classify_bird(label, parent_label)` maps each Wikidata record to one of the Knowledge Base classes (`Bird`, `Songbird`, `Raptor`, `Owl`, `Waterfowl`, `Penguin`, `Ostrich`, `Emu`, `Kiwi`) and assigns `typical_flies` (`True` or `False`).
4. **Deduplication & Export:** Duplicate Wikidata QIDs are removed (`drop_duplicates(subset=["qid"])`), and the artifacts are saved to:
   - `data/raw/wikidata_birds.json` (raw JSON snapshot)
   - `data/processed/birds_dataset.csv` (normalized tabular dataset)

---

## 3. Processed Dataset Schema & Summary

| Column | Type | Description |
| :--- | :--- | :--- |
| `qid` | `str` | Unique Wikidata entity identifier (e.g., `Q161829`) |
| `label` | `str` | English common or taxon name (e.g., `Emperor Penguin`) |
| `taxon_name` | `str` | Scientific binomial/taxon name (`wdt:P225`) |
| `parent_label` | `str` | Immediate parent taxon label (`wdt:P171`) |
| `category` | `str` | Mapped Knowledge Base class |
| `typical_flies` | `bool` | Baseline flight capability (`True` / `False`) |

### Dataset Statistics (`data/processed/birds_dataset.csv`)
- **Total Unique Records:** `134`
- **Typical Flight Distribution:** `129` flying (`True`), `5` flightless (`False`)
- **Category Breakdown:**
  - `Bird`: 112
  - `Waterfowl`: 11
  - `Songbird`: 3
  - `Raptor`: 2
  - `Penguin`: 2
  - `Owl`: 1
  - `Ostrich`: 1
  - `Emu`: 1
  - `Kiwi`: 1

---

## 4. Reproducibility & Limitations

- **Offline Reproducibility:** Once fetched, `data/raw/wikidata_birds.json` and `data/processed/birds_dataset.csv` act as a local cache so the Streamlit UI (`app.py`) and `pytest` suite run deterministically without requiring live network access.
- **Limitations:** Wikidata taxonomy coverage is uneven across orders (Passeriformes are over-represented relative to Raptors/Waterfowl), and contextual exceptions (e.g., `InjuredWing`, `Molting`) are instance-level states modeled in `data/knowledge_base/rules.yaml` rather than taxonomic facts in Wikidata.
