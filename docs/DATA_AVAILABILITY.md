# Data Availability

## What is in this repository

This repository contains the **code, codebooks, and pre-computed figures** needed to reproduce the analysis. It does **not** contain the raw 88 policy documents.

## Why the policy documents are not included

The 88 academic publisher GenAI policy documents analyzed in this study are publicly available on each publisher's official website. They are not redistributed in this repository because:

1. Individual publisher policy documents may be subject to copyright held by the publisher
2. Policies may be updated over time; redistributing static copies could create version conflicts
3. Direct download from the publisher's website ensures users receive the most current and authoritative version

## How to obtain the corpus

The complete document inventory with DOIs, official URLs, access dates, and version identifiers is available in `docs/corpus_inventory.csv` (to be populated upon publication).

Each document can be downloaded directly from the publisher's website using the URLs in the inventory.

## Corpus structure expected by the pipeline

Place the 88 .docx files in `data/corpus/`. The pipeline expects filenames following the convention:

```
PUBLISHERNAME.docx              (single-version policy)
PUBLISHERNAME (1).docx          (multi-version policy, earliest)
PUBLISHERNAME (2).docx          (multi-version policy, second)
...
```

The Publisher_Family detection logic in `01_preprocess_corpus.py` recognizes the following publisher families by filename prefix:

- ACS, APA, BMJ, Cambridge, COPE, Cureus, De_Gruyter, Elsevier, Emerald, Frontiers, IEEE, JHUP, John_Benjamins, MDPI, Oxford, RSC, SAGE, S_Karger, Springer_Nature_family (includes Springer Nature, BMC, Nature Portfolio, Macmillan, Palgrave, Springer Open), Taylor_and_Francis, UChicago, Wiley

## Reproducibility statement

A reviewer or researcher can fully reproduce the analytical findings by:

1. Downloading the 88 documents using the inventory in `docs/corpus_inventory.csv`
2. Placing them in `data/corpus/`
3. Running the four pipeline scripts in order

The expected outputs (statistical results and figures) are pre-computed in this repository for verification purposes.

## Aggregate data sharing

To support replication while respecting publisher copyright, the following aggregate-level data are made publicly available:

- The Floridi codebook (`codebooks/floridi_codebook.json`)
- The stakeholder lexicon (`codebooks/stakeholder_lexicon.json`)
- The obligation lexicon (`codebooks/obligation_lexicon.json`)
- The statistical test outputs (`results/statistical_results.xlsx` — generated when pipeline runs)
- The six figures (`figures/`)

Raw paragraph text is not included.

## Contact

For requests related to corpus reconstruction or methodology questions, contact: [author email]
