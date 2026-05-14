"""
02_apply_codebook.py
=====================
Applies the Floridi, Stakeholder, and Obligation codebooks to the paragraph
corpus, producing binary indicators per paragraph for each construct.

Inputs:
    results/df_para.parquet  : Output of 01_preprocess_corpus.py
    codebooks/floridi_codebook.json
    codebooks/stakeholder_lexicon.json
    codebooks/obligation_lexicon.json

Outputs:
    results/df_coded.parquet  : Paragraph-level coding matrix
        Columns: file_name, para_id, paragraph_text, Publisher_Family,
                 Floridi_<principle>, SH_<stakeholder>, OB_<verb>, ACT_<action>,
                 sentiment_compound

Usage:
    python3 scripts/02_apply_codebook.py

Reproducibility:
    Deterministic rule-based matching. No stochastic operations.
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


def load_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def match_any(text_lower: str, phrases: list[str]) -> int:
    """Return 1 if any phrase appears in text_lower (with space padding), else 0."""
    for p in phrases:
        if f" {p} " in text_lower or text_lower.startswith(f"{p} ") or text_lower.endswith(f" {p}"):
            return 1
    return 0


def apply_floridi(df: pd.DataFrame, codebook: dict) -> pd.DataFrame:
    """Apply Floridi five-principle coding."""
    for principle, spec in codebook["principles"].items():
        col = f"Floridi_{principle}"
        phrases = spec["trigger_phrases"]
        df[col] = df["text_lower"].apply(lambda x: match_any(x, phrases))
    return df


def apply_stakeholders(df: pd.DataFrame, lexicon: dict) -> pd.DataFrame:
    """Apply stakeholder coding."""
    for stakeholder, phrases in lexicon["stakeholders"].items():
        col = f"SH_{stakeholder}"
        df[col] = df["text_lower"].apply(lambda x: match_any(x, phrases))
    return df


def apply_obligations(df: pd.DataFrame, lexicon: dict) -> pd.DataFrame:
    """Apply obligation verb and action type coding."""
    for verb_cat, phrases in lexicon["obligation_verbs"].items():
        col = f"OB_{verb_cat}"
        df[col] = df["text_lower"].apply(lambda x: match_any(x, phrases))

    for action_type, phrases in lexicon["action_types"].items():
        col = f"ACT_{action_type}"
        df[col] = df["text_lower"].apply(lambda x: match_any(x, phrases))

    return df


def apply_sentiment(df: pd.DataFrame) -> pd.DataFrame:
    """Apply VADER sentiment scoring."""
    analyzer = SentimentIntensityAnalyzer()
    df["sentiment_compound"] = df["paragraph_text"].astype(str).apply(
        lambda x: analyzer.polarity_scores(x)["compound"]
    )
    return df


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="results/df_para.parquet",
                        help="Input paragraph corpus parquet file")
    parser.add_argument("--codebooks-dir", default="codebooks/",
                        help="Directory containing the JSON codebooks")
    parser.add_argument("--output", default="results/df_coded.parquet",
                        help="Output path for the coded DataFrame")
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    codebooks_dir = Path(args.codebooks_dir).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        print("Run 01_preprocess_corpus.py first.")
        sys.exit(1)

    # Load
    print(f"Loading {input_path}")
    df = pd.read_parquet(input_path)
    print(f"  {len(df)} paragraphs, {df['Publisher_Family'].nunique()} publisher families")

    floridi_codebook = load_json(codebooks_dir / "floridi_codebook.json")
    stakeholder_lexicon = load_json(codebooks_dir / "stakeholder_lexicon.json")
    obligation_lexicon = load_json(codebooks_dir / "obligation_lexicon.json")

    # Prepare matching column
    df["text_lower"] = " " + df["paragraph_text"].astype(str).str.lower() + " "

    # Apply codebooks
    print("Applying Floridi codebook...")
    df = apply_floridi(df, floridi_codebook)

    print("Applying stakeholder lexicon...")
    df = apply_stakeholders(df, stakeholder_lexicon)

    print("Applying obligation lexicon...")
    df = apply_obligations(df, obligation_lexicon)

    print("Computing VADER sentiment...")
    df = apply_sentiment(df)

    # Drop helper column
    df = df.drop(columns=["text_lower"])

    # Save
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    print(f"\n✅ Saved coded corpus: {output_path}")

    # Summary
    floridi_cols = [c for c in df.columns if c.startswith("Floridi_")]
    print("\nFloridi principle coverage (%):")
    for col in floridi_cols:
        principle = col.replace("Floridi_", "")
        rate = df[col].mean() * 100
        print(f"  {principle:20s}: {rate:5.2f}%")


if __name__ == "__main__":
    main()
