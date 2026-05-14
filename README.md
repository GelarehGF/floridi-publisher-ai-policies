# Floridi Ethics Analysis of Publisher GenAI Policies

Computational content analysis of 88 academic publisher generative AI policies through the Floridi and Cowls (2019) five-principle ethical framework. This repository accompanies the manuscript *"Selective Translation of AI Ethics Principles in Academic Publisher Policies: Documenting the Justice Gap and Role-Differentiated Accountability"* (Paper A).

## Quick navigation

| What you want | Where to find it |
|---|---|
| Reproduce the analysis | `notebooks/PaperA_Floridi_Pipeline.ipynb` |
| Codebook (Floridi five principles) | `codebooks/floridi_codebook.json` |
| Stakeholder and obligation lexicons | `codebooks/stakeholder_lexicon.json`, `codebooks/obligation_lexicon.json` |
| Pre-computed figures | `figures/` |
| Statistical results in tabular form | `results/` (generated when notebook runs) |
| Methodology and data availability | `docs/METHODOLOGY.md` |

## What is in this repository

This repository contains the **Floridi ethics analysis only** — the code and resources for reproducing Paper A's findings on the Justice gap and role-differentiated governance. A companion repository handles the Technology Acceptance Model analysis presented in Paper B.

### Findings reproduced by this pipeline

1. **The Justice gap.** Fairness language appears in only 3.6% of paragraphs across 88 publisher policy documents and carries statistically negative sentiment compared to other Floridi principles.
2. **Role-differentiated governance.** Authors, reviewers, and editors are assigned distinct primary directives (accountability, confidentiality, and transparency, respectively), with the omnibus chi-square test of independence yielding χ² = 101.67, p < 0.001.
3. **Stakeholder strictness hierarchy.** Publishers regulate vendors and AI systems with substantially stricter language than they apply to themselves.
4. **Temporal evolution.** Eight statistically significant longitudinal trends across multi-version publisher policies, including the only family (COPE) where Justice language is actively expanding.

## Repository structure

```
.
├── README.md                          ← This file
├── LICENSE                            ← MIT License
├── requirements.txt                   ← Python dependencies
├── .gitignore                         ← Excludes data, outputs, and credentials
│
├── notebooks/
│   └── PaperA_Floridi_Pipeline.ipynb  ← Main analytical pipeline
│
├── codebooks/
│   ├── floridi_codebook.json          ← Five-principle trigger lexicon
│   ├── stakeholder_lexicon.json       ← Ten-category stakeholder triggers
│   └── obligation_lexicon.json        ← Obligation verbs and action types
│
├── scripts/
│   ├── 01_preprocess_corpus.py        ← Corpus loading and paragraph extraction
│   ├── 02_apply_codebook.py           ← Rule-based deterministic coding
│   ├── 03_statistical_tests.py        ← Welch t-tests, Pearson, Fisher exact
│   └── 04_generate_figures.py         ← Six publication-quality figures
│
├── figures/
│   ├── Figure_1_Floridi_Coverage.png
│   ├── Figure_2_Sentiment_by_Theme.png
│   ├── Figure_3_Temporal_Evolution.png
│   ├── Figure_4_Stakeholder_Network.png
│   ├── Figure_5_Role_Directives.png
│   └── Figure_6_Strictness_Hierarchy.png
│
└── docs/
    ├── METHODOLOGY.md                 ← Detailed methodology
    ├── DATA_AVAILABILITY.md           ← Data access and copyright notes
    └── CITATION.cff                   ← Citation metadata for GitHub
```

## How to reproduce the analysis

### Option A: Run in Google Colab (recommended)

1. Open `notebooks/PaperA_Floridi_Pipeline.ipynb` in [Google Colab](https://colab.research.google.com/).
2. Mount your Google Drive containing the 88 policy documents.
3. Update the corpus path in Cell 1.
4. Run all cells. The pipeline executes deterministically (SEED = 42).

### Option B: Run locally

```bash
git clone https://github.com/USERNAME/floridi-publisher-ai-policies.git
cd floridi-publisher-ai-policies
pip install -r requirements.txt
jupyter notebook notebooks/PaperA_Floridi_Pipeline.ipynb
```

The corpus directory containing the 88 .docx files must be placed at `data/corpus/` (gitignored — see `docs/DATA_AVAILABILITY.md`).

## Reproducibility

- **Random seed:** All stochastic procedures (bootstrap resampling, stratified sampling) use `SEED = 42`.
- **Library versions:** Pinned in `requirements.txt`.
- **Deterministic coding:** The rule-based substring matching procedure is fully reproducible from the JSON codebooks in `codebooks/`.

## Data availability

The 88 policy documents analyzed in this study are publicly available on each publisher's official website. They are not redistributed in this repository because individual policy documents may be subject to publisher copyright. The document inventory with DOIs and access dates is available in `docs/DATA_AVAILABILITY.md`.

## Citation

If you use this code or methodology, please cite:

> Gelareh Frahadian, Iliana Paulino Fernández and Mohsen Ghodrat . (2026). Selective translation of AI ethics principles in academic publisher policies: Documenting the Justice gap and role-differentiated accountability. 

Citation metadata is available in `docs/CITATION.cff`.

## License

The code in this repository is released under the MIT License (see `LICENSE`).

The Floridi and Cowls (2019) framework is the intellectual property of its authors; this repository operationalizes the framework for empirical analysis but does not modify the underlying principles.

## Companion repository

The Technology Acceptance Model analysis (Paper B) is available in a separate repository: `tam-publisher-ai-policies` (link to be added when Paper B is released).

## Contact

For questions about the methodology or data: [author email]

For bug reports or code issues: open an issue in this repository.
