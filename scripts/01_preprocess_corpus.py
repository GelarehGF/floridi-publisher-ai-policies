"""
01_preprocess_corpus.py
========================
Loads the 88 publisher policy documents from a corpus directory and extracts
paragraph-level text into a single DataFrame.

Inputs:
    --corpus-dir : Path to directory containing the 88 .docx files
                   (default: data/corpus/)

Outputs:
    results/df_para.parquet  : Paragraph-level DataFrame
        Columns: file_name, para_id, paragraph_text, Publisher_Family

Usage:
    python3 scripts/01_preprocess_corpus.py --corpus-dir data/corpus/

Reproducibility:
    SEED = 42 (used downstream for stratified sampling)
"""
import argparse
import os
import re
import sys
from pathlib import Path

import pandas as pd
from docx import Document


SEED = 42


# Publisher family detection from filename
FAMILY_PATTERNS = [
    (r"^acs",                      "ACS"),
    (r"^apa",                      "APA"),
    (r"^bmj",                      "BMJ"),
    (r"^bmc",                      "Springer_Nature_family"),
    (r"^cambridge",                "Cambridge"),
    (r"^cope",                     "COPE"),
    (r"^cureus",                   "Cureus"),
    (r"^de\s*gruyter",             "De_Gruyter"),
    (r"^elsevier",                 "Elsevier"),
    (r"^emerald",                  "Emerald"),
    (r"^frontiers",                "Frontiers"),
    (r"^ieee",                     "IEEE"),
    (r"^jhup",                     "JHUP"),
    (r"^john\s*benjamins",         "John_Benjamins"),
    (r"^karger|^s[._\s-]*karger",  "S_Karger"),
    (r"^mdpi",                     "MDPI"),
    (r"^nature\s*portfolio",       "Springer_Nature_family"),
    (r"^oxford",                   "Oxford"),
    (r"^palgrave",                 "Springer_Nature_family"),
    (r"^macmillan",                "Springer_Nature_family"),
    (r"^rsc",                      "RSC"),
    (r"^sage",                     "SAGE"),
    (r"^springer",                 "Springer_Nature_family"),
    (r"^taylor.*francis|^tandf",   "Taylor_and_Francis"),
    (r"^uchicago",                 "UChicago"),
    (r"^wiley|^wieley",            "Wiley"),
]

MIN_PARAGRAPH_CHARS = 15


def detect_family(filename: str) -> str:
    """Return the canonical publisher family for a given filename."""
    name = filename.lower().strip()
    for pattern, family in FAMILY_PATTERNS:
        if re.match(pattern, name):
            return family
    return "Other"


def extract_paragraphs(filepath: Path) -> list[str]:
    """Extract paragraph text from both narrative paragraphs and table cells."""
    doc = Document(str(filepath))
    paragraphs = []

    # Narrative paragraphs
    for p in doc.paragraphs:
        text = p.text.strip()
        if text and len(text) >= MIN_PARAGRAPH_CHARS:
            paragraphs.append(text)

    # Table cell content
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    text = p.text.strip()
                    if text and len(text) >= MIN_PARAGRAPH_CHARS:
                        paragraphs.append(text)

    return paragraphs


def build_corpus(corpus_dir: Path) -> pd.DataFrame:
    """Load all .docx files in corpus_dir and return a paragraph-level DataFrame."""
    docx_files = sorted([
        f for f in corpus_dir.iterdir()
        if f.suffix.lower() == ".docx" and not f.name.startswith("~$")
    ])

    if not docx_files:
        raise FileNotFoundError(f"No .docx files found in {corpus_dir}")

    print(f"Found {len(docx_files)} documents in {corpus_dir}")

    rows = []
    for filepath in docx_files:
        filename = filepath.name
        family = detect_family(filename)
        try:
            paragraphs = extract_paragraphs(filepath)
        except Exception as e:
            print(f"  WARNING: Could not parse {filename}: {e}")
            continue

        for i, text in enumerate(paragraphs):
            rows.append({
                "file_name": filename,
                "para_id": f"{filename}_p{i:04d}",
                "paragraph_text": text,
                "Publisher_Family": family,
            })

    df = pd.DataFrame(rows)
    print(f"\nExtracted {len(df)} paragraphs from {df['file_name'].nunique()} documents")
    print(f"Publisher families: {df['Publisher_Family'].nunique()}")
    return df


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-dir", default="data/corpus/",
                        help="Directory containing the 88 .docx files")
    parser.add_argument("--output-dir", default="results/",
                        help="Output directory for the parquet file")
    args = parser.parse_args()

    corpus_dir = Path(args.corpus_dir).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    if not corpus_dir.exists():
        print(f"ERROR: Corpus directory does not exist: {corpus_dir}")
        print("Place the 88 .docx files in this directory and re-run.")
        sys.exit(1)

    df_para = build_corpus(corpus_dir)
    output_path = output_dir / "df_para.parquet"
    df_para.to_parquet(output_path, index=False)
    print(f"\n✅ Saved: {output_path}")

    # Per-family summary
    summary = (
        df_para.groupby("Publisher_Family")
        .agg(documents=("file_name", "nunique"), paragraphs=("para_id", "count"))
        .sort_values("paragraphs", ascending=False)
    )
    print("\nCorpus summary:")
    print(summary.to_string())


if __name__ == "__main__":
    main()
