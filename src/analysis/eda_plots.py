"""Charts for the EDA notebook.

Each function draws one chart with the project's styling, shows it and returns the figure.
Pass ``show=False`` to draw without displaying (for scripts and tests).
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


SATISFACTION_COLOURS = {"Positive": "#5295F5", "Neutral": "#64C77E", "Negative": "#F58A55"}
RATING_COLOURS = ["#b2182b", "#ef8a62", "#fddbc7", "#67a9cf", "#2166ac"]


def set_eda_style() -> None:
    """Notebook-wide display options and chart theme."""
    pd.set_option("display.max_columns", None)
    pd.set_option("display.float_format", "{:.2f}".format)
    sns.set_theme(style="whitegrid", palette="Set2")
    plt.rcParams["figure.figsize"] = (12, 6)


def _finish(fig, show: bool):
    fig.tight_layout()

    if show:
        plt.show()
        plt.close(fig)
        return None

    return fig


# --------------------------------------------------------------------------- #
# EDA 1
# --------------------------------------------------------------------------- #
def plot_monthly_lines(data, y, title, ylabel, ylim=None, neutral_line=False, show=True):
    """One line per app across months (volume, mean rating or negative share)."""
    fig = plt.figure(figsize=(15, 7))
    sns.lineplot(data=data, x="year_month", y=y, hue="app_name", marker="o")
    plt.title(title, fontsize=15, fontweight="bold")
    plt.xlabel("Month")
    plt.ylabel(ylabel)
    if ylim:
        plt.ylim(*ylim)
    plt.xticks(rotation=45)
    if neutral_line:
        plt.axhline(y=3, color="red", linestyle="--", alpha=0.6, label="Neutral Rating")
    plt.legend(title="Banking Application")
    return _finish(fig, show)


def plot_satisfaction_by_app(app_satisfaction, show=True):
    """Grouped bars of negative, neutral and positive shares for each app."""
    long = app_satisfaction.reset_index().melt(
        id_vars="app_name", var_name="satisfaction", value_name="percentage"
    )
    fig = plt.figure(figsize=(12, 6))
    sns.barplot(data=long, x="app_name", y="percentage", hue="satisfaction", palette=SATISFACTION_COLOURS)
    plt.title("Customer Satisfaction Distribution by Banking Application", fontsize=14, fontweight="bold")
    plt.xlabel("Banking Application")
    plt.ylabel("Percentage of Reviews (%)")
    plt.ylim(0, 100)
    plt.legend(title="Customer Satisfaction")
    return _finish(fig, show)


def plot_version_ratings(version_analysis, show=True):
    """One bar chart of mean rating by app version for each app."""
    figures = []
    for app in version_analysis["app_name"].unique():
        app_data = version_analysis[version_analysis["app_name"] == app].sort_values("average_rating")
        fig = plt.figure(figsize=(12, 7))
        sns.barplot(data=app_data, x="average_rating", y="appVersion")
        plt.title(f"Average Customer Rating by App Version - {app}", fontsize=14, fontweight="bold")
        plt.xlabel("Average Rating")
        plt.ylabel("Application Version")
        plt.xlim(1, 5)
        figures.append(_finish(fig, show))
    return figures


# --------------------------------------------------------------------------- #
# EDA 2
# --------------------------------------------------------------------------- #
def plot_category_distribution(cat_counts, cat_pct, show=True):
    """Horizontal bars of every primary category, coloured by experience group."""
    fig, ax = plt.subplots(figsize=(11, 6))
    colours = [
        "#2E8B57" if "POSITIVE" in c else "#95A5A6" if "OTHER" in c or "UNCLEAR" in c else "#2C5F8A"
        for c in cat_counts.index
    ]
    bars = ax.barh(cat_counts.index[::-1], cat_counts.values[::-1], color=colours[::-1])
    ax.set_title(f"Distribution of Customer Review Categories (n = {cat_counts.sum():,})",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Number of Reviews")
    ax.set_ylabel("Primary Category")
    ax.set_xlim(0, cat_counts.max() * 1.2)
    for bar, count, pct in zip(bars, cat_counts.values[::-1], cat_pct.values[::-1]):
        ax.text(bar.get_width() + 6, bar.get_y() + bar.get_height() / 2, f"{count} ({pct:.1f}%)",
                va="center", fontsize=9.5, fontweight="bold")
    return _finish(fig, show)


def plot_complaint_ranking(comp_counts, comp_pct, show=True):
    """Ranked horizontal bars of complaint categories."""
    fig, ax = plt.subplots(figsize=(11, 5))
    bars = ax.barh(comp_counts.index[::-1], comp_counts.values[::-1], color="#C0392B")
    ax.set_title(f"Most Commonly Reported Customer Complaints (n = {comp_counts.sum()})",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Number of Complaint Reviews")
    ax.set_ylabel("Complaint Category")
    ax.set_xlim(0, comp_counts.max() * 1.28)
    for bar, count, pct in zip(bars, comp_counts.values[::-1], comp_pct.values[::-1]):
        ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height() / 2, f"{count} ({pct:.1f}% of complaints)",
                va="center", fontsize=9.5, fontweight="bold")
    return _finish(fig, show)


def plot_heatmap(table, title, xlabel, ylabel, cbar_label, figsize=(9, 4.5), show=True):
    """Annotated percentage heatmap."""
    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(table, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=0.5,
                cbar_kws={"label": cbar_label}, ax=ax)
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    return _finish(fig, show)


# --------------------------------------------------------------------------- #
# EDA 3
# --------------------------------------------------------------------------- #
def plot_average_rating_by_category(category_ratings, show=True):
    """Mean rating per category with a reference line at the neutral rating of 3."""
    fig = plt.figure(figsize=(12, 7))
    sns.barplot(data=category_ratings, x="average_rating", y="primary_category", color="steelblue")
    plt.axvline(x=3, color="red", linestyle="--", linewidth=1.5, label="Neutral rating (3)")
    plt.title("Average Customer Ratings by Review Category", fontsize=14, fontweight="bold")
    plt.xlabel("Average Customer Rating")
    plt.ylabel("Primary Review Category")
    plt.xlim(0, 5)
    plt.legend()
    return _finish(fig, show)


def plot_rating_distribution(rating_distribution, show=True):
    """100% stacked bars of 1 to 5 star ratings within each category."""
    ax = rating_distribution.plot(kind="barh", stacked=True, figsize=(12, 7), color=RATING_COLOURS)
    plt.title("Customer Ratings by Issue Category", fontsize=14, fontweight="bold")
    plt.xlabel("Percentage of Reviews (%)")
    plt.ylabel("Issue Category")
    plt.xlim(0, 100)
    plt.legend(title="Rating", labels=["1 Star", "2 Stars", "3 Stars", "4 Stars", "5 Stars"],
               bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.grid(axis="x", linestyle="--", alpha=0.3)
    return _finish(ax.figure, show)


def plot_negative_rating_by_category(negative_summary, show=True):
    """Share of 1-2 star ratings per category, labelled."""
    fig = plt.figure(figsize=(12, 7))
    ax = sns.barplot(data=negative_summary, x="negative_rating_percentage", y="primary_category",
                     color="steelblue")
    for bar in ax.patches:
        width = bar.get_width()
        ax.text(width + 1, bar.get_y() + bar.get_height() / 2, f"{width:.1f}%", va="center")
    plt.title("Percentage of Negative Ratings by Issue Category", fontsize=14, fontweight="bold")
    plt.xlabel("Negative Ratings (%)")
    plt.ylabel("Primary Issue Category")
    plt.xlim(0, 105)
    return _finish(fig, show)


# --------------------------------------------------------------------------- #
# MVP sample
# --------------------------------------------------------------------------- #
def plot_mvp_category_counts(df, show=True):
    """Count of reviews per primary category in the 60-review MVP sample."""
    order = df["primary_category"].value_counts().index
    fig = plt.figure(figsize=(10, 5))
    sns.countplot(data=df, y="primary_category", order=order)
    plt.title("Distribution of Customer Feedback Categories")
    plt.xlabel("Number of Reviews")
    plt.ylabel("Primary Category")
    return _finish(fig, show)


def plot_mvp_categories_by_app(app_category_counts, show=True):
    """Stacked bars of category counts for each app in the MVP sample."""
    ax = app_category_counts.plot(kind="bar", stacked=True, figsize=(12, 6))
    plt.title("Customer Feedback Categories Across Banking Applications")
    plt.xlabel("Banking Application")
    plt.ylabel("Number of Reviews")
    plt.xticks(rotation=0)
    plt.legend(title="Feedback Category", bbox_to_anchor=(1.05, 1))
    return _finish(ax.figure, show)


def plot_review_length(df, show=True):
    """Histogram of review length in characters."""
    fig = plt.figure(figsize=(9, 5))
    sns.histplot(df["review_length"], bins=15, kde=True)
    plt.title("Distribution of Review Lengths")
    plt.xlabel("Number of Characters")
    plt.ylabel("Number of Reviews")
    return _finish(fig, show)
