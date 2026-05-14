"""
03_statistical_tests.py
========================
Runs the four statistical analyses reported in the manuscript Results section.

Tests:
    1. Welch's t-tests on sentiment differences across Floridi themes (RQ1)
    2. Pearson correlations for temporal evolution per multi-version family (RQ1)
    3. Pearson chi-square omnibus + Fisher exact pairwise for role differentiation (RQ2)
    4. Bootstrap CIs (10,000 resamples) for stakeholder deontic strictness (RQ2)

Inputs:
    results/df_coded.parquet  : Output of 02_apply_codebook.py

Outputs:
    results/statistical_results.xlsx  : Multi-sheet Excel workbook with all test outputs

Usage:
    python3 scripts/03_statistical_tests.py

Reproducibility:
    SEED = 42 (used for bootstrap resampling)
"""
import argparse
import re
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, fisher_exact, pearsonr, ttest_ind


SEED = 42


def welch_sentiment_comparisons(df: pd.DataFrame) -> pd.DataFrame:
    """Pairwise Welch's t-tests on sentiment across Floridi themes."""
    floridi_cols = [c for c in df.columns if c.startswith("Floridi_")]
    results = []
    for a, b in combinations(floridi_cols, 2):
        sa = df[df[a] == 1]["sentiment_compound"]
        sb = df[df[b] == 1]["sentiment_compound"]
        if len(sa) >= 10 and len(sb) >= 10:
            t, p = ttest_ind(sa, sb, equal_var=False)
            results.append({
                "Theme_A": a.replace("Floridi_", ""),
                "Mean_A": round(sa.mean(), 4),
                "N_A": len(sa),
                "Theme_B": b.replace("Floridi_", ""),
                "Mean_B": round(sb.mean(), 4),
                "N_B": len(sb),
                "Diff": round(sa.mean() - sb.mean(), 4),
                "t_statistic": round(t, 3),
                "p_value": round(p, 5),
                "Significant_0.05": p < 0.05,
            })
    return pd.DataFrame(results)


def temporal_pearson_per_family(df: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation between version number and per-version theme rates."""
    def extract_version(fn):
        m = re.search(r"\((\d+)\)\.docx", str(fn))
        return int(m.group(1)) if m else None

    df = df.copy()
    df["Version"] = df["file_name"].apply(extract_version)
    floridi_cols = [c for c in df.columns if c.startswith("Floridi_")]

    file_stats = (
        df.groupby(["Publisher_Family", "Version", "file_name"])[floridi_cols]
        .mean()
        .reset_index()
    )

    results = []
    for fam, sub in file_stats.groupby("Publisher_Family"):
        if sub["Version"].dropna().nunique() < 3:
            continue
        for col in floridi_cols:
            s = sub[["Version", col]].dropna()
            if len(s) < 3:
                continue
            try:
                r, p = pearsonr(s["Version"].astype(float), s[col].astype(float))
                results.append({
                    "Family": fam,
                    "Theme": col.replace("Floridi_", ""),
                    "N_versions": len(s),
                    "Pearson_r": round(r, 3),
                    "p_value": round(p, 4),
                    "Direction": "increasing" if r > 0 else "decreasing",
                    "Significant_0.05": p < 0.05,
                })
            except Exception:
                pass
    return pd.DataFrame(results)


def role_differentiation_chi2_fisher(df: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Chi-square omnibus + Fisher exact pairwise on stakeholder × obligation."""
    sh_cols = [c for c in df.columns if c.startswith("SH_")]
    act_cols = [c for c in df.columns if c.startswith("ACT_")]

    # Build contingency table: stakeholders × action types
    contingency = pd.DataFrame(0, index=sh_cols, columns=act_cols, dtype=int)
    for sh in sh_cols:
        sub = df[df[sh] == 1]
        for act in act_cols:
            contingency.loc[sh, act] = int(sub[act].sum())

    chi2, p, dof, _ = chi2_contingency(contingency.values)
    omnibus = {
        "Chi2": round(chi2, 2),
        "df": dof,
        "p_value": p,
        "N_stakeholders": len(sh_cols),
        "N_action_types": len(act_cols),
    }

    # Pairwise Fisher exact for Authors vs Reviewers vs Editors
    focal = ["SH_Authors", "SH_Reviewers", "SH_Editors"]
    pair_results = []
    for a, b in combinations(focal, 2):
        for act in act_cols:
            a_pos = int(((df[a] == 1) & (df[act] == 1)).sum())
            a_neg = int(((df[a] == 1) & (df[act] == 0)).sum())
            b_pos = int(((df[b] == 1) & (df[act] == 1)).sum())
            b_neg = int(((df[b] == 1) & (df[act] == 0)).sum())
            if min(a_pos + a_neg, b_pos + b_neg) < 5:
                continue
            try:
                odds, p_val = fisher_exact([[a_pos, a_neg], [b_pos, b_neg]])
            except Exception:
                odds, p_val = np.nan, np.nan
            pair_results.append({
                "Stakeholder_A": a.replace("SH_", ""),
                "Stakeholder_B": b.replace("SH_", ""),
                "Action": act.replace("ACT_", ""),
                "Rate_A": round(a_pos / (a_pos + a_neg), 4) if (a_pos + a_neg) > 0 else np.nan,
                "Rate_B": round(b_pos / (b_pos + b_neg), 4) if (b_pos + b_neg) > 0 else np.nan,
                "Odds_Ratio": round(odds, 3) if not np.isnan(odds) else np.nan,
                "p_value": round(p_val, 5) if not np.isnan(p_val) else np.nan,
                "Significant_0.05": (not np.isnan(p_val)) and p_val < 0.05,
            })

    return omnibus, pd.DataFrame(pair_results)


def bootstrap_strictness(df: pd.DataFrame, n_boot: int = 10000, seed: int = SEED) -> pd.DataFrame:
    """Bootstrap 95% CIs for deontic strictness per stakeholder."""
    sh_cols = [c for c in df.columns if c.startswith("SH_")]
    rng = np.random.default_rng(seed)

    results = []
    for sh in sh_cols:
        sub = df[df[sh] == 1]
        n = len(sub)
        if n == 0:
            continue

        boots = []
        for _ in range(n_boot):
            idx = rng.integers(0, n, n)
            s = sub.iloc[idx]
            strict = s["OB_Must"].sum() + s["OB_Cannot"].sum()
            soft = s["OB_May"].sum() + s["OB_Should"].sum()
            if soft > 0:
                boots.append(strict / soft)

        if not boots:
            continue

        boots_arr = np.array(boots)
        results.append({
            "Stakeholder": sh.replace("SH_", ""),
            "N_paragraphs": n,
            "Strictness_median": round(float(np.median(boots_arr)), 3),
            "CI_lo_95": round(float(np.percentile(boots_arr, 2.5)), 3),
            "CI_hi_95": round(float(np.percentile(boots_arr, 97.5)), 3),
        })

    return pd.DataFrame(results).sort_values("Strictness_median", ascending=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="results/df_coded.parquet",
                        help="Coded corpus parquet file")
    parser.add_argument("--output", default="results/statistical_results.xlsx",
                        help="Output Excel workbook")
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        print("Run 02_apply_codebook.py first.")
        sys.exit(1)

    df = pd.read_parquet(input_path)
    print(f"Loaded {len(df)} coded paragraphs")

    print("\n--- RQ1.1 Welch t-tests on sentiment ---")
    sentiment_df = welch_sentiment_comparisons(df)
    sig_sent = sentiment_df["Significant_0.05"].sum()
    print(f"  {sig_sent} of {len(sentiment_df)} pairwise comparisons significant at p<0.05")

    print("\n--- RQ1.2 Pearson temporal trends ---")
    temporal_df = temporal_pearson_per_family(df)
    sig_temp = temporal_df["Significant_0.05"].sum() if len(temporal_df) else 0
    print(f"  {sig_temp} of {len(temporal_df)} temporal correlations significant at p<0.05")

    print("\n--- RQ2.1 Chi-square + Fisher exact for role differentiation ---")
    omnibus, pair_df = role_differentiation_chi2_fisher(df)
    print(f"  Omnibus chi-square: {omnibus['Chi2']}, df = {omnibus['df']}, p = {omnibus['p_value']:.3e}")

    print("\n--- RQ2.2 Bootstrap strictness CIs ---")
    strict_df = bootstrap_strictness(df)
    print(strict_df.to_string(index=False))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path) as writer:
        sentiment_df.to_excel(writer, sheet_name="Sentiment_Welch_t", index=False)
        temporal_df.to_excel(writer, sheet_name="Temporal_Pearson", index=False)
        pd.DataFrame([omnibus]).to_excel(writer, sheet_name="Role_Chi2_Omnibus", index=False)
        pair_df.to_excel(writer, sheet_name="Role_Fisher_Pairwise", index=False)
        strict_df.to_excel(writer, sheet_name="Strictness_Bootstrap_CI", index=False)

    print(f"\n✅ Saved: {output_path}")


if __name__ == "__main__":
    main()
