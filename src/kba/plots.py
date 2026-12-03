"""Charts for the KBA survey analysis. Each function draws one chart, shows it and returns the figure."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

YEAR_COLOURS = {"2023": "#9ecae1", "2024": "#2b6cb0"}
PART_COLOURS = {"Promoters": "#2f855a", "Passives": "#a0aec0", "Detractors": "#c53030"}


def _finish(fig, show):
    fig.tight_layout()
    if show:
        plt.show()
    return fig


def plot_year_bars(table, title, xlabel, ylabel="Share of respondents (%)", show=True):
    """Grouped bars of a 2023 vs 2024 table (categories on the x axis)."""
    fig, ax = plt.subplots(figsize=(10, 5.5))
    years = [c for c in ("2023", "2024") if c in table.columns]
    positions = np.arange(len(table))
    width = 0.8 / len(years)
    for k, year in enumerate(years):
        bars = ax.bar(positions + k * width, table[year], width, label=year, color=YEAR_COLOURS[year])
        ax.bar_label(bars, fmt="%.1f", fontsize=8, padding=2)
    ax.set_xticks(positions + width * (len(years) - 1) / 2)
    ax.set_xticklabels(table.index, rotation=0)
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    ax.title.set_fontweight("bold")
    ax.legend(title="Survey year")
    return _finish(fig, show)


def plot_horizontal_ranking(table, label_col, value_col, title, xlabel, show=True, colour="#2b6cb0"):
    fig, ax = plt.subplots(figsize=(10, 5.5))
    data = table.sort_values(value_col)
    bars = ax.barh(data[label_col], data[value_col], color=colour)
    ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
    ax.set(title=title, xlabel=xlabel)
    ax.title.set_fontweight("bold")
    ax.set_xlim(0, data[value_col].max() * 1.15)
    return _finish(fig, show)


def plot_nps_breakdown(chart_loyalty, show=True):
    """Stacked promoter/passive/detractor bars for each year, with the reported NPS as a label."""
    fig, ax = plt.subplots(figsize=(9, 4.5))
    years = ["2023", "2024"]
    left = np.zeros(len(years))
    for part in ("Promoters", "Passives", "Detractors"):
        values = chart_loyalty.loc[part, years].astype(float).to_numpy()
        ax.barh(years, values, left=left, color=PART_COLOURS[part], label=part)
        for y, (l, v) in enumerate(zip(left, values)):
            ax.text(l + v / 2, y, f"{v:.1f}%", ha="center", va="center", color="white", fontweight="bold")
        left += values
    for y, year in enumerate(years):
        ax.text(101, y, f"NPS {chart_loyalty.loc['Net Promoter Score', year]:.1f}", va="center", fontweight="bold")
    ax.set(title="Customer loyalty: promoters, passives and detractors", xlabel="Share of respondents (%)",
           xlim=(0, 118))
    ax.title.set_fontweight("bold")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, -0.38), ncol=3)
    return _finish(fig, show)


def plot_switching_drivers(drivers, show=True):
    """Switching factors: chart value and narrative value, so disagreements are visible."""
    data = drivers.sort_values("highest_reported")
    fig, ax = plt.subplots(figsize=(10, 6))
    y = np.arange(len(data))
    ax.hlines(y, data["lowest_reported"], data["highest_reported"], color="#cbd5e0", linewidth=3, zorder=1)
    ax.scatter(data["chart_value_p25"], y, color="#2b6cb0", label="Chart (p. 25)", zorder=2, s=60)
    ax.scatter(data["narrative_value_p24"], y, color="#dd6b20", label="Narrative (p. 24)", zorder=2,
               s=60, marker="D")
    ax.set_yticks(y)
    ax.set_yticklabels(data["chart_factor"])
    ax.set(title="Factors influencing customers to switch banks (2024)",
           xlabel="Share of respondents (%), multiple answers allowed")
    ax.title.set_fontweight("bold")
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    return _finish(fig, show)


def plot_county_shares(counties, show=True):
    fig, ax = plt.subplots(figsize=(9, 5))
    data = counties.sort_values("percent_of_respondents")
    bars = ax.barh(data["county"], data["percent_of_respondents"], color="#4a5568")
    ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
    ax.set(title="Respondents by county (counties named in the report)", xlabel="Share of respondents (%)")
    ax.title.set_fontweight("bold")
    ax.set_xlim(0, data["percent_of_respondents"].max() * 1.15)
    return _finish(fig, show)


def plot_side_by_side(left, right, left_title, right_title, title, left_label, right_label,
                      left_xlabel, right_xlabel, show=True):
    """Two ranked bar charts with separate axes, for measures that are not on the same scale."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    for ax, data, name, value, header, xlabel, colour in (
        (axes[0], left, left_label, "value", left_title, left_xlabel, "#2b6cb0"),
        (axes[1], right, right_label, "value", right_title, right_xlabel, "#c05621"),
    ):
        data = data.sort_values(value)
        bars = ax.barh(data[name], data[value], color=colour)
        ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
        ax.set(title=header, xlabel=xlabel)
        ax.set_xlim(0, data[value].max() * 1.18)
    fig.suptitle(title, fontsize=14, fontweight="bold")
    return _finish(fig, show)
