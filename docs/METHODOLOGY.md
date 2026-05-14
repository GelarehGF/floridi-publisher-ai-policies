# Methodology

This document describes the methodology used in the Floridi ethics analysis of publisher GenAI policies.

## Research Design

This study uses computational content analysis to examine how academic publishers operationalize generative AI ethics through policy documents. The analytical strategy follows the text-as-data tradition in policy research (Grimmer & Stewart, 2013; Wilkerson & Casas, 2017). The procedure is deterministic and rule-based, ensuring full reproducibility.

## Corpus

| Property | Value |
|---|---|
| Number of documents | 88 |
| Number of publisher families | 21 |
| Number of paragraphs (after preprocessing) | 4,068 |
| AI-relevant paragraphs (mentioning AI/LLM/GenAI/ChatGPT) | ~2,053 |
| Date range of documents | 2023–2025 |
| Language | English only |

### Inclusion criteria

- Document explicitly addresses GenAI, LLMs, ChatGPT, or AI-assisted writing
- Publicly available without paywall
- Published by an academic publisher, journal, or scholarly editorial body
- Available in English

### Exclusion criteria

- Documents addressing AI only in research methodology (not in writing)
- News articles, blog posts, opinion pieces
- Superseded versions
- Documents under 5 paragraphs after extraction

## Unit of Analysis

The paragraph is the unit of analysis. Sentence-level coding is too sparse for ethical framing detection; document-level coding loses the granularity required for stakeholder-differentiation analysis.

## Preprocessing

1. DOCX parsing using `python-docx`
2. Paragraph extraction from both narrative text and table cells
3. Whitespace normalization
4. Paragraphs under 15 characters discarded as non-substantive
5. No stemming, lemmatization, or stopword removal (rule-based coding requires exact lexical preservation)

## Coding Procedure

### Coding architecture

Three-layer paragraph-level coding:

1. **Floridi five-principle ethical coding** (Beneficence, Non-maleficence, Autonomy, Justice, Explicability)
2. **Stakeholder coding** (10 categories including Authors, Reviewers, Editors, Publishers, AI Systems, Vendors)
3. **Obligation coding** (5 verb categories + 8 action types)

Multi-label coding is permitted: a paragraph may invoke multiple Floridi principles or stakeholder categories simultaneously.

### Coding method

Deterministic substring matching at the paragraph level. Each paragraph receives a binary indicator (0/1) for each construct. The rule-based approach prioritizes interpretability and reproducibility over the probabilistic flexibility of machine-learning classifiers, consistent with the methodological recommendations of Grimmer and Stewart (2013) for high-stakes policy text analysis.

### Inter-rater reliability

Inter-rater reliability is assessed on a stratified random sample of 200 paragraphs drawn proportionally from all 21 publisher families using a fixed random seed (`SEED = 42`). Two independent coders, trained on a 20-paragraph calibration set drawn from outside the validation sample, code each paragraph for the five Floridi categories. Cohen's κ is computed for each construct, with substantial agreement (κ ≥ 0.61) defined as the acceptance threshold (Landis & Koch, 1977).

## Statistical Procedures

| Test | Purpose | Use |
|---|---|---|
| Welch's t-test | Sentiment differences across Floridi themes | RQ1 |
| Pearson correlation | Temporal evolution within multi-version families | RQ1 |
| Pearson chi-square | Omnibus test of stakeholder × obligation independence | RQ2 |
| Fisher exact test | Pairwise stakeholder role comparisons (low cell counts) | RQ2 |
| Bootstrap resampling (10,000 iterations) | 95% CIs for deontic strictness per stakeholder | RQ2 |

All p-values are reported as two-sided. Where multiple comparisons are presented, individual p-values are reported alongside Bonferroni-adjusted significance thresholds where appropriate.

## Computational Environment

- **Language:** Python 3.12
- **Platform:** Google Colab or local Jupyter notebook
- **Key libraries:** pandas, numpy, scipy, scikit-learn, networkx, matplotlib, python-docx, vaderSentiment
- **Random seed:** All stochastic procedures use `SEED = 42`

## Reproducibility

The complete pipeline can be reproduced by running the four scripts in order:

```bash
python3 scripts/01_preprocess_corpus.py --corpus-dir data/corpus/
python3 scripts/02_apply_codebook.py
python3 scripts/03_statistical_tests.py
python3 scripts/04_generate_figures.py
```

Or by running the all-in-one notebook:

```bash
jupyter notebook notebooks/PaperA_Floridi_Pipeline.ipynb
```

## References

Grimmer, J., & Stewart, B. M. (2013). Text as data: The promise and pitfalls of automatic content analysis methods for political texts. *Political Analysis, 21*(3), 267–297. https://doi.org/10.1093/pan/mps028

Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics, 33*(1), 159–174. https://doi.org/10.2307/2529310

Wilkerson, J., & Casas, A. (2017). Large-scale computerized text analysis in political science: Opportunities and challenges. *Annual Review of Political Science, 20*, 529–544. https://doi.org/10.1146/annurev-polisci-052615-025542
