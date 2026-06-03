"""
charts.py
---------
All 10 required chart types for the Bank Marketing Data Visualization Dashboard.
Each function accepts a filtered DataFrame and returns a matplotlib Figure.

Theme: Warm Autumn / Gold Premium Dark Theme
"""

import warnings
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

matplotlib.use("Agg")  # Non-interactive backend for Streamlit
warnings.filterwarnings("ignore")

# ── Premium Dark Warm Theme Color Palette ─────────────────────────────────────
DARK_BG         = "#130d07"  # Deep dark warm brown
PANEL_BG        = "#251a12"  # Rich dark wood panel background
TEXT_COLOR      = "#fcf1e3"  # Warm cream / off-white text
GRID_COLOR      = "#3a281d"  # Warm dark brown gridlines

# Accents
ACCENT_AMBER    = "#f4a261"  # Soft orange / amber
ACCENT_EMERALD  = "#2a9d8f"  # Emerald / teal green
ACCENT_CORAL    = "#e76f51"  # Warm coral / rust red
ACCENT_GOLD     = "#e9c46a"  # Warm rich gold
ACCENT_YELLOW   = "#ffd166"  # Soft bright yellow

# Outcome Palette
OUTCOME_PALETTE = {"Yes": "#2a9d8f", "No": "#e76f51"}  # Yes is Emerald, No is Coral
OUTCOME_ORDER   = ["Yes", "No"]

# Font dictionaries for consistent styling
FONT_TITLE = {"fontsize": 13, "fontweight": "bold", "color": TEXT_COLOR, "pad": 10}
FONT_LABEL = {"fontsize": 10, "color": TEXT_COLOR}
FONT_TICK  = {"labelsize": 8.5, "colors": TEXT_COLOR}

# Chronological sorting lists
MONTH_ORDER = ["mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
DAY_ORDER   = ["mon", "tue", "wed", "thu", "fri"]


# ── Axis Styling & Construction Helpers ───────────────────────────────────────

def _style_axes(ax, title: str, xlabel: str = "", ylabel: str = ""):
    """Apply uniform dark-theme styling to a matplotlib axes object."""
    ax.set_facecolor(PANEL_BG)
    ax.set_title(title, **FONT_TITLE)
    if xlabel:
        ax.set_xlabel(xlabel, **FONT_LABEL)
    if ylabel:
        ax.set_ylabel(ylabel, **FONT_LABEL)
    ax.tick_params(**FONT_TICK)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRID_COLOR)
    ax.spines["bottom"].set_color(GRID_COLOR)
    ax.yaxis.label.set_color(TEXT_COLOR)
    ax.xaxis.label.set_color(TEXT_COLOR)


def _make_fig(figsize=(8, 5)):
    """Create a single plot figure with the dashboard dark background."""
    fig, ax = plt.subplots(figsize=figsize, facecolor=DARK_BG)
    return fig, ax


def _empty_chart(message="No data matches current filters"):
    """Return a placeholder figure when the filtered dataset contains no records."""
    fig, ax = _make_fig()
    ax.set_facecolor(PANEL_BG)
    ax.text(
        0.5, 0.5, message,
        ha="center", va="center",
        fontsize=13, color=ACCENT_CORAL,
        transform=ax.transAxes
    )
    ax.axis("off")
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 1. PIE CHART — Subscription Outcome Proportion
# ─────────────────────────────────────────────────────────────────────────────

def plot_subscription_pie(df: pd.DataFrame) -> plt.Figure:
    """Pie chart showing proportional distribution of term deposit subscription outcomes (Yes/No)."""
    if df.empty:
        return _empty_chart("No data for Subscription Ratio")

    counts = df["y_label"].value_counts()
    colors = [OUTCOME_PALETTE.get(cat, ACCENT_AMBER) for cat in counts.index]
    explode = [0.03] * len(counts)

    fig, ax = _make_fig(figsize=(7, 5))
    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=None,
        autopct="%1.1f%%",
        startangle=140,
        colors=colors,
        explode=explode,
        wedgeprops={"edgecolor": DARK_BG, "linewidth": 1.8},
        pctdistance=0.72,
    )
    for at in autotexts:
        at.set_color(DARK_BG)
        at.set_fontsize(10.5)
        at.set_fontweight("bold")

    patches = [
        mpatches.Patch(color=OUTCOME_PALETTE.get(cat, ACCENT_AMBER), label=f"{cat} ({count:,})")
        for cat, count in zip(counts.index, counts.values)
    ]
    ax.legend(
        handles=patches, loc="lower right",
        framealpha=0.15, labelcolor=TEXT_COLOR,
        facecolor=PANEL_BG, edgecolor=GRID_COLOR, fontsize=9.5
    )
    ax.set_facecolor(DARK_BG)
    ax.set_title("📈 Subscription Ratio (y)", **FONT_TITLE)
    fig.tight_layout()
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 2. HISTOGRAM — Client Age Distribution
# ─────────────────────────────────────────────────────────────────────────────

def plot_age_histogram(df: pd.DataFrame) -> plt.Figure:
    """Histogram of client ages with a KDE curve overlay."""
    if df.empty:
        return _empty_chart("No data for Age Distribution")

    fig, ax = _make_fig()
    ax.set_facecolor(PANEL_BG)

    sns.histplot(
        data=df, x="age", bins=30,
        color=ACCENT_AMBER, edgecolor=DARK_BG, linewidth=0.5,
        kde=True, line_kws={"color": ACCENT_GOLD, "lw": 2},
        ax=ax
    )

    mean_age = df["age"].mean()
    median_age = df["age"].median()

    ax.axvline(mean_age, color=ACCENT_CORAL, lw=1.8, ls="--",
               label=f"Mean: {mean_age:.1f}")
    ax.axvline(median_age, color=ACCENT_GOLD, lw=1.8, ls=":",
               label=f"Median: {median_age:.1f}")

    ax.legend(
        facecolor=PANEL_BG, edgecolor=GRID_COLOR,
        labelcolor=TEXT_COLOR, fontsize=8.5
    )
    _style_axes(ax, "🎂 Client Age Distribution", "Age (years)", "Frequency")
    ax.yaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.4)
    fig.tight_layout()
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 3. LINE CHART — Average Call Duration Trend by Month
# ─────────────────────────────────────────────────────────────────────────────

def plot_duration_trend_by_month(df: pd.DataFrame) -> plt.Figure:
    """Line chart showing average call duration (seconds) by month, broken down by subscription."""
    if df.empty:
        return _empty_chart("No data for Call Duration Trend")

    # Map month strings to chronological categories for stable group sorting
    df_sorted = df.copy()
    df_sorted["month_cat"] = pd.Categorical(df_sorted["month"].str.lower(), categories=MONTH_ORDER, ordered=True)
    
    # Calculate group averages
    trend_all = df_sorted.groupby("month_cat", observed=False)["duration"].mean().reset_index()
    trend_yes = df_sorted[df_sorted["y_label"] == "Yes"].groupby("month_cat", observed=False)["duration"].mean().reset_index()
    trend_no  = df_sorted[df_sorted["y_label"] == "No"].groupby("month_cat", observed=False)["duration"].mean().reset_index()

    fig, ax = _make_fig(figsize=(8.5, 5))
    ax.set_facecolor(PANEL_BG)

    # Plot trend lines
    ax.plot(trend_all["month_cat"].astype(str), trend_all["duration"], color=ACCENT_GOLD, lw=2.5, marker="o", label="Overall Avg")
    ax.plot(trend_yes["month_cat"].astype(str), trend_yes["duration"], color=ACCENT_EMERALD, lw=1.8, ls="--", marker="s", ms=4, label="Subscribed (Yes)")
    ax.plot(trend_no["month_cat"].astype(str), trend_no["duration"], color=ACCENT_CORAL, lw=1.8, ls=":", marker="^", ms=4, label="Not Subscribed (No)")

    ax.legend(facecolor=PANEL_BG, edgecolor=GRID_COLOR, labelcolor=TEXT_COLOR, fontsize=8.5)
    ax.yaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.4)
    _style_axes(ax, "📞 Avg Call Duration Trend by Month", "Last Contact Month", "Duration (seconds)")
    fig.tight_layout()
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 4. BAR CHART — Subscription Rate by Job Category
# ─────────────────────────────────────────────────────────────────────────────

def plot_subscription_rate_by_job(df: pd.DataFrame) -> plt.Figure:
    """Horizontal bar chart comparing subscription success rates (%) across job types."""
    if df.empty:
        return _empty_chart("No data for Job Comparison")

    # Compute subscription percentage per job
    job_stats = df.groupby("job_label")["subscribed"].agg(["count", "mean"]).reset_index()
    job_stats["rate"] = job_stats["mean"] * 100
    job_stats = job_stats.sort_values("rate", ascending=True)  # Ascending for clean bottom-up plot

    fig, ax = _make_fig(figsize=(9, 5))
    ax.set_facecolor(PANEL_BG)

    colors = [ACCENT_AMBER if r < 10 else (ACCENT_GOLD if r < 20 else ACCENT_EMERALD) for r in job_stats["rate"]]
    
    bars = ax.barh(job_stats["job_label"], job_stats["rate"], color=colors, edgecolor=DARK_BG, linewidth=0.6)

    # Annotate bar percentages
    for bar in bars:
        w = bar.get_width()
        ax.text(
            w + 0.5, bar.get_y() + bar.get_height() / 2,
            f"{w:.1f}%", ha="left", va="center",
            color=TEXT_COLOR, fontsize=8, fontweight="bold"
        )

    ax.xaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.4)
    _style_axes(ax, "💼 Subscription Success Rate by Job Type", "Subscription Rate (%)", "Job Category")
    ax.set_xlim(0, max(job_stats["rate"].max() + 5, 10))  # Ensure padding for annotations
    fig.tight_layout()
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 5. SCATTER PLOT — Age vs Last Contact Duration
# ─────────────────────────────────────────────────────────────────────────────

def plot_age_vs_duration(df: pd.DataFrame) -> plt.Figure:
    """Scatter plot displaying Client Age vs last contact call duration (seconds), colored by outcome."""
    if df.empty:
        return _empty_chart("No data for Age vs Duration Scatter")

    fig, ax = _make_fig(figsize=(8, 5))
    ax.set_facecolor(PANEL_BG)

    # Plot separately to preserve specific colors and legend matching
    for cat in OUTCOME_ORDER:
        sub = df[df["y_label"] == cat]
        if sub.empty:
            continue
        ax.scatter(
            sub["age"], sub["duration"],
            c=OUTCOME_PALETTE[cat], label=f"Subscribed: {cat}",
            alpha=0.55, s=15, edgecolors="none"
        )

    # Plot a robust poly trend line on full data
    if len(df) > 10:
        z = np.polyfit(df["age"], df["duration"], 1)
        p = np.poly1d(z)
        xline = np.linspace(df["age"].min(), df["age"].max(), 100)
        ax.plot(xline, p(xline), color=ACCENT_GOLD, lw=2, ls="--", label="Trend Line")

    ax.legend(facecolor=PANEL_BG, edgecolor=GRID_COLOR, labelcolor=TEXT_COLOR, fontsize=8.5)
    ax.yaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.3)
    ax.xaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.3)
    _style_axes(ax, "🔵 Client Age vs Last Contact Call Duration", "Age (years)", "Duration (seconds)")
    fig.tight_layout()
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 6. BOX PLOT — Call Duration Distribution by Marital Status
# ─────────────────────────────────────────────────────────────────────────────

def plot_duration_boxplot_by_marital(df: pd.DataFrame) -> plt.Figure:
    """Box plots representing call duration distributions (seconds) across marital categories."""
    if df.empty:
        return _empty_chart("No data for Box Plot")

    mar_groups = sorted(df["marital_label"].unique().tolist())
    data = [df[df["marital_label"] == m]["duration"].dropna().values for m in mar_groups]
    
    # Palette mapping
    colors = [ACCENT_AMBER, ACCENT_GOLD, ACCENT_EMERALD, ACCENT_CORAL][:len(mar_groups)]

    fig, ax = _make_fig(figsize=(8, 5))
    ax.set_facecolor(PANEL_BG)

    bp = ax.boxplot(
        data, patch_artist=True, notch=True,
        whiskerprops={"color": TEXT_COLOR, "lw": 1.2},
        capprops={"color": TEXT_COLOR, "lw": 1.5},
        medianprops={"color": ACCENT_YELLOW, "lw": 2},
        flierprops={"marker": "o", "markersize": 3.5, "linestyle": "none",
                    "markerfacecolor": ACCENT_CORAL, "alpha": 0.5},
        boxprops={"linewidth": 1.0}
    )

    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax.set_xticks(range(1, len(mar_groups) + 1))
    ax.set_xticklabels(mar_groups)
    ax.yaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.4)
    _style_axes(ax, "📦 Call Duration Distribution by Marital Status", "Marital Status", "Duration (seconds)")
    fig.tight_layout()
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 7. HEATMAP — Feature Correlation Matrix
# ─────────────────────────────────────────────────────────────────────────────

def plot_economic_correlation(df: pd.DataFrame) -> plt.Figure:
    """Heatmap showing Pearson correlations among all social, economic, and campaign indicators."""
    # Select numeric features
    numeric_cols = ["age", "duration", "campaign", "pdays", "previous",
                    "emp.var.rate", "cons.price.idx", "cons.conf.idx", "euribor3m", "nr.employed", "subscribed"]
    
    # Keep only columns present in dataframe
    valid_cols = [c for c in numeric_cols if c in df.columns]
    
    if df.empty or len(df) < 5 or len(valid_cols) < 2:
        return _empty_chart("Not enough data to calculate correlations")

    corr = df[valid_cols].corr()

    fig, ax = plt.subplots(figsize=(10, 7.5), facecolor=DARK_BG)
    ax.set_facecolor(PANEL_BG)

    # Half correlation mask
    mask = np.zeros_like(corr, dtype=bool)
    mask[np.triu_indices_from(mask, k=1)] = True

    # Custom gold-copper-teal diverging palette
    cmap = sns.diverging_palette(20, 220, as_cmap=True)

    sns.heatmap(
        corr, ax=ax, annot=True, fmt=".2f",
        cmap="copper", center=0,
        linewidths=0.4, linecolor=DARK_BG,
        annot_kws={"size": 8, "color": TEXT_COLOR},
        cbar_kws={"shrink": 0.75, "pad": 0.02}
    )

    ax.set_title("🌡️ Social/Economic Context Feature Correlations", **FONT_TITLE)
    ax.tick_params(**FONT_TICK)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=35, ha="right", color=TEXT_COLOR)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0, color=TEXT_COLOR)

    # Style heatmap colorbar
    cbar = ax.collections[0].colorbar
    cbar.ax.yaxis.set_tick_params(color=TEXT_COLOR)
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color=TEXT_COLOR)

    fig.tight_layout()
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 8. AREA CHART — Stacked Campaign Contacts by Month
# ─────────────────────────────────────────────────────────────────────────────

def plot_contacts_area_by_month(df: pd.DataFrame) -> plt.Figure:
    """Stacked area chart of marketing campaign contact volume (Subscribed vs Not) chronologically."""
    if df.empty:
        return _empty_chart("No data for Campaign Contacts Area Chart")

    df_sorted = df.copy()
    df_sorted["month_cat"] = pd.Categorical(df_sorted["month"].str.lower(), categories=MONTH_ORDER, ordered=True)

    # Calculate month aggregation counts
    months_str = [str(m) for m in MONTH_ORDER if m in df_sorted["month"].unique()]
    if not months_str:
        return _empty_chart("No chronological month records found")

    yes_counts = []
    no_counts = []
    for m in MONTH_ORDER:
        sub_m = df_sorted[df_sorted["month"] == m]
        yes_counts.append(int((sub_m["y_label"] == "Yes").sum()))
        no_counts.append(int((sub_m["y_label"] == "No").sum()))

    # Keep only active months
    active_indices = [i for i, m in enumerate(MONTH_ORDER) if m in df_sorted["month"].unique()]
    x_labels = [MONTH_ORDER[i].upper() for i in active_indices]
    y_yes = [yes_counts[i] for i in active_indices]
    y_no  = [no_counts[i] for i in active_indices]

    fig, ax = _make_fig(figsize=(9, 5))
    ax.set_facecolor(PANEL_BG)

    # Stackplot: Yes on top of No, colors matched to Outcome Palette
    ax.stackplot(
        x_labels,
        y_no, y_yes,
        labels=["Not Subscribed (No)", "Subscribed (Yes)"],
        colors=[OUTCOME_PALETTE["No"], OUTCOME_PALETTE["Yes"]],
        alpha=0.72
    )

    ax.legend(loc="upper left", facecolor=PANEL_BG, edgecolor=GRID_COLOR,
              labelcolor=TEXT_COLOR, fontsize=8.5)
    ax.yaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.4)
    _style_axes(ax, "📐 Total Contacts Volume Stacked by Subscription Outcome", "Last Contact Month", "Number of Contacts")
    fig.tight_layout()
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 9. COUNT PLOT — Day of Week Contact Volume
# ─────────────────────────────────────────────────────────────────────────────

def plot_day_of_week_counts(df: pd.DataFrame) -> plt.Figure:
    """Grouped column chart showcasing count of marketing call contacts by day of week."""
    if df.empty:
        return _empty_chart("No data for Day of Week Analysis")

    df_sorted = df.copy()
    df_sorted["day_cat"] = pd.Categorical(df_sorted["day_of_week"].str.lower(), categories=DAY_ORDER, ordered=True)
    df_sorted = df_sorted.sort_values("day_cat")

    # Aggregate counts
    days_present = [d for d in DAY_ORDER if d in df_sorted["day_of_week"].unique()]
    
    fig, ax = _make_fig(figsize=(9, 5))
    ax.set_facecolor(PANEL_BG)

    # Grouped count bar plotting
    sns.countplot(
        data=df_sorted, x="day_cat", hue="y_label",
        hue_order=OUTCOME_ORDER, palette=OUTCOME_PALETTE,
        edgecolor=DARK_BG, linewidth=0.6, ax=ax
    )

    ax.legend(title="Subscribed", facecolor=PANEL_BG, edgecolor=GRID_COLOR,
              labelcolor=TEXT_COLOR, title_fontsize=9, fontsize=8)
    ax.yaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.4)
    _style_axes(ax, "🔢 Marketing Contacts Volume by Day of Week", "Day of the Week", "Count of Contacts")
    ax.set_xticklabels([d.upper() for d in days_present])
    fig.tight_layout()
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# 10. VIOLIN PLOT — Euribor 3-Month Rate Distribution by Subscription Outcome
# ─────────────────────────────────────────────────────────────────────────────

def plot_euribor_violin_by_outcome(df: pd.DataFrame) -> plt.Figure:
    """Violin plot revealing the Euribor 3-Month daily indicator distribution across subscription outcomes."""
    if df.empty:
        return _empty_chart("No data for Euribor Violin Analysis")

    fig, ax = _make_fig(figsize=(8, 5))
    ax.set_facecolor(PANEL_BG)

    categories = [cat for cat in OUTCOME_ORDER if cat in df["y_label"].unique()]
    colors = [OUTCOME_PALETTE[cat] for cat in categories]
    data = [df[df["y_label"] == cat]["euribor3m"].dropna().values for cat in categories]

    parts = ax.violinplot(
        data, positions=range(1, len(categories) + 1),
        showmeans=True, showmedians=True,
        showextrema=True, widths=0.6
    )

    for pc, color in zip(parts["bodies"], colors):
        pc.set_facecolor(color)
        pc.set_alpha(0.6)
        pc.set_edgecolor(TEXT_COLOR)
        pc.set_linewidth(1.0)

    # Style violin stats indicators
    parts["cmeans"].set_color(ACCENT_GOLD)
    parts["cmeans"].set_linewidth(2.2)
    parts["cmedians"].set_color(ACCENT_YELLOW)
    parts["cmedians"].set_linewidth(1.8)
    parts["cbars"].set_color(TEXT_COLOR)
    parts["cmins"].set_color(TEXT_COLOR)
    parts["cmaxes"].set_color(TEXT_COLOR)

    ax.set_xticks(range(1, len(categories) + 1))
    ax.set_xticklabels(categories)

    # Custom stats legend
    mean_patch = mpatches.Patch(color=ACCENT_GOLD, label="Mean")
    med_patch  = mpatches.Patch(color=ACCENT_YELLOW, label="Median")
    ax.legend(handles=[mean_patch, med_patch], facecolor=PANEL_BG,
              edgecolor=GRID_COLOR, labelcolor=TEXT_COLOR, fontsize=8.5)

    ax.yaxis.grid(True, color=GRID_COLOR, linestyle="--", alpha=0.4)
    _style_axes(ax, "🎻 Euribor 3-Month Rate Distribution by Subscription Outcome",
                "Subscribed (y)", "Euribor 3-Month Rate (Daily)")
    fig.tight_layout()
    return fig
