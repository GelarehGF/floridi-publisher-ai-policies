"""
04_generate_figures.py
=======================
Generates the six publication-quality figures for Paper A.

Inputs:
    results/df_coded.parquet         : Output of 02_apply_codebook.py
    results/statistical_results.xlsx : Output of 03_statistical_tests.py

Outputs (in figures/ directory):
    Figure_1_Floridi_Coverage_Network.png
    Figure_2_Sentiment_by_Theme.png
    Figure_3_Temporal_Evolution.png
    Figure_4_Stakeholder_Network.png
    Figure_5_Role_Directives.png
    Figure_6_Strictness_Hierarchy.png

Usage:
    python3 scripts/04_generate_figures.py

Reproducibility:
    SEED = 42 for any layout randomization.
"""
import argparse
import re
import sys
from itertools import combinations
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd


SEED = 42
np.random.seed(SEED)

FLORIDI_COLORS = {
    "Beneficence":     "#2E7D32",
    "Non_maleficence": "#F57C00",
    "Autonomy":        "#1565C0",
    "Justice":         "#C62828",
    "Explicability":   "#6A1B9A",
}


def figure_1_floridi_coverage(df: pd.DataFrame, out_path: Path):
    """Figure 1. Floridi ethical coverage network with MET/PARTIAL/NOT MET."""
    floridi_cols = [c for c in df.columns if c.startswith("Floridi_")]
    coverage = {c.replace("Floridi_", ""): df[c].mean() * 100 for c in floridi_cols}

    fig, ax = plt.subplots(figsize=(11, 8))
    sorted_principles = sorted(coverage.items(), key=lambda x: -x[1])
    names = [p[0] for p in sorted_principles]
    values = [p[1] for p in sorted_principles]

    colors = []
    for v in values:
        if v >= 15:
            colors.append("#2E7D32")
        elif v >= 5:
            colors.append("#F57C00")
        else:
            colors.append("#C62828")

    bars = ax.barh(names, values, color=colors, edgecolor="black", linewidth=1.5)
    for bar, val in zip(bars, values):
        ax.text(val + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%", va="center", fontsize=11, fontweight="bold")

    ax.axvline(15, color="green", linestyle="--", alpha=0.5, label="MET threshold (≥15%)")
    ax.axvline(5, color="orange", linestyle="--", alpha=0.5, label="PARTIAL threshold (≥5%)")
    ax.set_xlabel("Coverage (% of paragraphs)", fontsize=12)
    ax.set_title("Figure 1. Floridi Ethical Coverage Across Publisher AI Policies\n"
                 f"N = {len(df):,} paragraphs from 88 publisher documents",
                 fontsize=13, fontweight="bold")
    ax.legend(loc="lower right", fontsize=10)
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"  ✓ {out_path.name}")


def figure_2_sentiment_by_theme(df: pd.DataFrame, out_path: Path):
    """Figure 2. Sentiment polarity by Floridi theme."""
    floridi_cols = [c for c in df.columns if c.startswith("Floridi_")]

    rows = []
    for col in floridi_cols:
        sub = df[df[col] == 1]["sentiment_compound"]
        if len(sub) >= 10:
            rows.append({
                "Theme": col.replace("Floridi_", ""),
                "Mean": sub.mean(),
                "Pct_Negative": (sub < 0).mean() * 100,
                "Pct_Positive": (sub > 0).mean() * 100,
                "N": len(sub),
            })
    sent_df = pd.DataFrame(rows).sort_values("Mean")

    fig, axes = plt.subplots(1, 2, figsize=(15, 5))
    colors = ["#C62828" if v < 0 else "#2E7D32" for v in sent_df["Mean"]]
    axes[0].barh(sent_df["Theme"], sent_df["Mean"], color=colors,
                 edgecolor="black", linewidth=1)
    axes[0].axvline(0, color="black", linewidth=0.8)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Mean VADER compound sentiment")
    axes[0].set_title("Sentiment polarity by theme", fontweight="bold")

    x = np.arange(len(sent_df))
    w = 0.4
    axes[1].bar(x - w / 2, sent_df["Pct_Positive"], w, label="% Positive", color="#2E7D32")
    axes[1].bar(x + w / 2, sent_df["Pct_Negative"], w, label="% Negative", color="#C62828")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(sent_df["Theme"], rotation=20, ha="right")
    axes[1].set_ylabel("% of paragraphs")
    axes[1].set_title("Polarity distribution by theme", fontweight="bold")
    axes[1].legend()

    plt.suptitle("Figure 2. Sentiment Polarity by Floridi Theme", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"  ✓ {out_path.name}")


def figure_3_temporal_evolution(df: pd.DataFrame, out_path: Path):
    """Figure 3. Temporal evolution per publisher family."""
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

    multi_v_fams = [
        f for f, n in file_stats.groupby("Publisher_Family")["Version"].nunique().items()
        if n >= 3
    ]

    if not multi_v_fams:
        print("  ⚠ No multi-version families with ≥3 versions; skipping Figure 3")
        return

    cols = 3
    rows = (len(multi_v_fams) + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(15, 4.5 * rows), squeeze=False)

    for idx, fam in enumerate(multi_v_fams):
        r_idx, c_idx = idx // cols, idx % cols
        sub = file_stats[file_stats["Publisher_Family"] == fam].sort_values("Version")
        ax = axes[r_idx][c_idx]
        for col in floridi_cols:
            theme = col.replace("Floridi_", "")
            ax.plot(sub["Version"], sub[col], marker="o", label=theme,
                    color=FLORIDI_COLORS.get(theme, "gray"))
        ax.set_title(f"{fam} (versions {int(sub['Version'].min())}\u2013{int(sub['Version'].max())})",
                     fontweight="bold")
        ax.set_xlabel("Version")
        ax.set_ylabel("Rate")
        ax.grid(alpha=0.3)
        if idx == 0:
            ax.legend(loc="upper left", fontsize=8)

    for j in range(len(multi_v_fams), rows * cols):
        axes[j // cols][j % cols].axis("off")

    plt.suptitle("Figure 3. Temporal Evolution of Floridi Coverage Across Publisher Versions",
                 fontsize=14, fontweight="bold", y=1.002)
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"  ✓ {out_path.name}")


def figure_4_stakeholder_network(df: pd.DataFrame, out_path: Path):
    """Figure 4. Stakeholder co-occurrence network (revised, readable layout)."""
    sh_cols = [c for c in df.columns if c.startswith("SH_")]
    totals = {c.replace("SH_", ""): int(df[c].sum()) for c in sh_cols}

    # Co-occurrence
    cooccur = {}
    sh_names = list(totals.keys())
    for a, b in combinations(sh_names, 2):
        both = int(((df[f"SH_{a}"] == 1) & (df[f"SH_{b}"] == 1)).sum())
        if both > 0:
            cooccur[(a, b)] = both

    # Fixed layout
    pos = {
        "Authors":      (0.0, 2.0), "Reviewers": (-2.0, 1.8), "Editors": (2.0, 1.8),
        "AI_Systems":   (3.0, 0.0), "Vendors":   (3.2, -1.3),
        "Publishers":   (-3.0, 0.0), "Institutions": (-3.2, -1.3), "Funders": (-2.0, -2.4),
        "Readers":      (0.5, -2.4), "Subjects":  (1.8, -2.6),
    }
    label_offsets = {
        "Authors": (0, 0.55, "center", "bottom"),
        "Reviewers": (-0.50, 0.05, "right", "center"),
        "Editors": (0.50, 0.05, "left", "center"),
        "AI_Systems": (0.55, 0.05, "left", "center"),
        "Vendors": (0.40, 0.05, "left", "center"),
        "Publishers": (-0.55, 0.05, "right", "center"),
        "Institutions": (-0.45, 0.05, "right", "center"),
        "Funders": (0, -0.45, "center", "top"),
        "Readers": (0, -0.50, "center", "top"),
        "Subjects": (0.40, -0.10, "left", "center"),
    }
    group_colors = {"Production": "#1565C0", "Institutional": "#E65100",
                    "Receiving": "#2E7D32", "Technology": "#C62828"}
    group_of = {
        "Authors": "Production", "Reviewers": "Production", "Editors": "Production",
        "Publishers": "Institutional", "Institutions": "Institutional", "Funders": "Institutional",
        "Readers": "Receiving", "Subjects": "Receiving",
        "AI_Systems": "Technology", "Vendors": "Technology",
    }

    fig, ax = plt.subplots(figsize=(14, 11))
    ax.set_facecolor("#FAFAFA")

    edges = sorted(cooccur.items(), key=lambda x: x[1])
    max_w = max(cooccur.values()) if cooccur else 1
    MIN_CO = 10
    for (a, b), w in edges:
        if w < MIN_CO or a not in pos or b not in pos:
            continue
        width = 0.6 + (w / max_w) * 10
        same_group = group_of[a] == group_of[b]
        color = "#263238" if same_group else "#90A4AE"
        alpha = 0.85 if w > max_w * 0.3 else 0.45
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]],
                linewidth=width, color=color, alpha=alpha, zorder=1)

    max_total = max(totals.values())
    for s, (x, y) in pos.items():
        n = totals.get(s, 0)
        size = 0.12 + 0.30 * np.sqrt(n / max_total)
        circle = plt.Circle((x, y), size, color=group_colors[group_of[s]],
                            ec="black", lw=2.2, zorder=3, alpha=0.95)
        ax.add_patch(circle)
        ax.text(x, y, f"{n}", ha="center", va="center",
                fontsize=12, fontweight="bold", color="white", zorder=4)
        dx, dy, ha, va = label_offsets[s]
        ax.text(x + dx, y + dy, s.replace("_", " "),
                ha=ha, va=va, fontsize=12, fontweight="bold", color="black", zorder=5,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                          edgecolor=group_colors[group_of[s]], linewidth=1.5, alpha=0.92))

    ax.set_title("Figure 4. Stakeholder Co-occurrence Network",
                 fontsize=15, fontweight="bold", pad=18)
    ax.set_xlim(-5.0, 7.5)
    ax.set_ylim(-3.8, 3.8)
    ax.set_aspect("equal")
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"  ✓ {out_path.name}")


def figure_5_role_directives(df: pd.DataFrame, out_path: Path):
    """Figure 5. Author/Reviewer/Editor directive heatmap."""
    sh_focal = ["Authors", "Reviewers", "Editors"]
    act_cols = [c for c in df.columns if c.startswith("ACT_")]
    act_names = [a.replace("ACT_", "") for a in act_cols]

    rates = pd.DataFrame(index=sh_focal, columns=act_names, dtype=float)
    for sh in sh_focal:
        sub = df[df[f"SH_{sh}"] == 1]
        n_sh = len(sub)
        for act, act_col in zip(act_names, act_cols):
            rates.loc[sh, act] = sub[act_col].sum() / n_sh if n_sh > 0 else np.nan

    fig, ax = plt.subplots(figsize=(13, 5))
    im = ax.imshow(rates.values.astype(float), cmap="Reds", aspect="auto", vmin=0)
    ax.set_xticks(range(len(act_names)))
    ax.set_xticklabels([a.replace("_", " ") for a in act_names], rotation=30, ha="right")
    ax.set_yticks(range(len(sh_focal)))
    ax.set_yticklabels(sh_focal, fontsize=12, fontweight="bold")
    for i in range(len(sh_focal)):
        for j in range(len(act_names)):
            v = rates.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                        color="white" if v > 0.20 else "black", fontsize=10)
    plt.colorbar(im, ax=ax, label="P(action | role)")
    ax.set_title("Figure 5. Role-Specific Primary Directives", fontweight="bold")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"  ✓ {out_path.name}")


def figure_6_strictness_hierarchy(strict_df: pd.DataFrame, out_path: Path):
    """Figure 6. Deontic strictness by stakeholder with bootstrap CIs."""
    fig, ax = plt.subplots(figsize=(11, 6))
    y = np.arange(len(strict_df))
    ax.barh(y, strict_df["Strictness_median"],
            xerr=[strict_df["Strictness_median"] - strict_df["CI_lo_95"],
                  strict_df["CI_hi_95"] - strict_df["Strictness_median"]],
            color="#37474F", alpha=0.85, capsize=4, edgecolor="black")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['Stakeholder']} (n={r['N_paragraphs']})"
                        for _, r in strict_df.iterrows()])
    ax.invert_yaxis()
    ax.axvline(1.0, color="red", linestyle="--", linewidth=1, label="Strict = Soft balance")
    ax.set_xlabel("Strictness = (Must + Cannot) / (May + Should), 95% CI")
    ax.set_title("Figure 6. Deontic Strictness Hierarchy Across Stakeholders\n"
                 "Higher = more prescriptive language", fontweight="bold")
    ax.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"  ✓ {out_path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="results/df_coded.parquet")
    parser.add_argument("--stats", default="results/statistical_results.xlsx")
    parser.add_argument("--output-dir", default="figures/")
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    stats_path = Path(args.stats).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        print(f"ERROR: {input_path} not found. Run 02_apply_codebook.py first.")
        sys.exit(1)
    if not stats_path.exists():
        print(f"ERROR: {stats_path} not found. Run 03_statistical_tests.py first.")
        sys.exit(1)

    df = pd.read_parquet(input_path)
    strict_df = pd.read_excel(stats_path, sheet_name="Strictness_Bootstrap_CI")
    # Focus strictness figure on the three core stakeholders for visual clarity
    focal = ["Vendors", "AI_Systems", "Authors", "Editors", "Reviewers",
             "Readers", "Subjects", "Institutions", "Funders", "Publishers"]
    strict_df = strict_df[strict_df["Stakeholder"].isin(focal)].copy()

    print(f"Generating figures in {output_dir}/")
    figure_1_floridi_coverage(df, output_dir / "Figure_1_Floridi_Coverage_Network.png")
    figure_2_sentiment_by_theme(df, output_dir / "Figure_2_Sentiment_by_Theme.png")
    figure_3_temporal_evolution(df, output_dir / "Figure_3_Temporal_Evolution.png")
    figure_4_stakeholder_network(df, output_dir / "Figure_4_Stakeholder_Network.png")
    figure_5_role_directives(df, output_dir / "Figure_5_Role_Directives.png")
    figure_6_strictness_hierarchy(strict_df, output_dir / "Figure_6_Strictness_Hierarchy.png")

    print(f"\n✅ All figures saved to {output_dir}/")


if __name__ == "__main__":
    main()
