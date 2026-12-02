"""Shared Plotly chart helpers used by Sauti Insights pages."""

import plotly.express as px


def category_bar_chart(data, category_column="category", title="Reviews by category"):
    counts = (
        data[category_column]
        .dropna()
        .value_counts()
        .rename_axis("Category")
        .reset_index(name="Reviews")
    )
    return px.bar(
        counts,
        x="Reviews",
        y="Category",
        orientation="h",
        title=title,
        text="Reviews",
        template="plotly_white",
    )


def app_bar_chart(data, app_column="app_name", title="Reviews by application"):
    counts = (
        data[app_column]
        .dropna()
        .value_counts()
        .rename_axis("Application")
        .reset_index(name="Reviews")
    )
    return px.bar(
        counts,
        x="Application",
        y="Reviews",
        title=title,
        text="Reviews",
        template="plotly_white",
    )
