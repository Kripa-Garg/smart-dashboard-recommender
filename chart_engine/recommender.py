"""
PROJECT: Data Visualization Assistant
MODULE: chart_engine/recommender.py
ROLE: Chart Recommendation Engine
"""

from __future__ import annotations

from itertools import combinations
from typing import Any

import pandas as pd


DEFAULT_MAX_RECOMMENDATIONS = 5
DEFAULT_LARGE_DATASET_THRESHOLD = 10_000
DEFAULT_HIGH_CARDINALITY_THRESHOLD = 10
DEFAULT_VERY_HIGH_CARDINALITY_THRESHOLD = 30
DEFAULT_STRONG_CORRELATION_THRESHOLD = 0.7


def _as_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [item for item in value if isinstance(item, str)]
    return []


def _column_types(analysis_result: dict[str, Any]) -> dict[str, list[str]]:
    column_types = analysis_result.get("column_types") or {}
    return {
        "numerical": _as_list(column_types.get("numerical")),
        "categorical": _as_list(column_types.get("categorical")),
        "datetime": _as_list(column_types.get("datetime")),
    }


def _estimate_row_count(analysis_result: dict[str, Any]) -> int | None:
    explicit_row_count = analysis_result.get("row_count")
    if isinstance(explicit_row_count, int) and explicit_row_count >= 0:
        return explicit_row_count

    basic_stats = analysis_result.get("basic_stats") or {}
    counts = []
    for stats in basic_stats.values():
        if isinstance(stats, dict):
            count_value = stats.get("count")
            if isinstance(count_value, (int, float)):
                counts.append(int(count_value))

    return max(counts) if counts else None


def _dataset_size_bucket(analysis_result: dict[str, Any], row_count: int | None) -> str | None:
    bucket = analysis_result.get("dataset_size_bucket")
    if isinstance(bucket, str):
        normalized = bucket.strip().lower()
        if normalized in {"small", "medium", "large"}:
            return normalized

    if isinstance(row_count, int):
        if row_count < 1000:
            return "small"
        if row_count < DEFAULT_LARGE_DATASET_THRESHOLD:
            return "medium"
        return "large"

    return None


def _category_cardinality(analysis_result: dict[str, Any]) -> dict[str, int]:
    raw_cardinality = (
        analysis_result.get("category_cardinality")
        or analysis_result.get("unique_values")
        or {}
    )

    if not isinstance(raw_cardinality, dict):
        return {}

    cardinality: dict[str, int] = {}
    for column, value in raw_cardinality.items():
        if isinstance(column, str) and isinstance(value, int) and value >= 0:
            cardinality[column] = value

    return cardinality


def _is_valid_correlation_matrix(correlation_matrix: Any) -> bool:
    return isinstance(correlation_matrix, pd.DataFrame) and not correlation_matrix.empty


def _is_large_dataset(row_count: int | None, size_bucket: str | None) -> bool:
    if size_bucket == "large":
        return True
    return isinstance(row_count, int) and row_count >= DEFAULT_LARGE_DATASET_THRESHOLD


def _primary_datetime_column(datetime_cols: list[str]) -> str | None:
    if not datetime_cols:
        return None

    preferred = [
        col for col in datetime_cols
        if any(token in col.lower() for token in ("date", "time", "timestamp"))
    ]
    return sorted(preferred or datetime_cols)[0]


def _adjust_priority(
    chart_type: str,
    base_score: int,
    row_count: int | None,
    size_bucket: str | None,
    cardinality: int | None = None,
) -> int:
    score = base_score
    large = _is_large_dataset(row_count, size_bucket)

    if large:
        if chart_type in {"scatter_plot", "regression_plot", "pair_plot"}:
            score -= 8
        if chart_type in {"heatmap", "line_chart", "area_chart", "bar_chart", "horizontal_bar_chart"}:
            score += 2

    if isinstance(cardinality, int) and cardinality > DEFAULT_VERY_HIGH_CARDINALITY_THRESHOLD:
        if chart_type in {"box_plot", "violin_plot"}:
            score -= 7
        if chart_type == "horizontal_bar_chart":
            score += 3

    return max(score, 1)


def get_correlation_pairs(
    correlation_matrix: Any,
    threshold: float = DEFAULT_STRONG_CORRELATION_THRESHOLD,
    limit: int = 3,
) -> list[dict[str, Any]]:
    if not _is_valid_correlation_matrix(correlation_matrix):
        return []

    strong_pairs: list[dict[str, Any]] = []
    columns = list(correlation_matrix.columns)

    for left, right in combinations(columns, 2):
        try:
            corr_value = correlation_matrix.loc[left, right]
        except Exception:
            continue

        if pd.isna(corr_value):
            continue

        corr_value = float(corr_value)
        if abs(corr_value) >= threshold:
            strong_pairs.append(
                {
                    "columns": [left, right],
                    "correlation": corr_value,
                    "strength": abs(corr_value),
                }
            )

    strong_pairs.sort(key=lambda item: item["strength"], reverse=True)
    return strong_pairs[:limit]


def generate_chart_reasons(
    chart_type: str,
    columns: list[str],
    context: dict[str, Any] | None = None,
) -> str:
    context = context or {}
    row_count = context.get("row_count")
    correlation = context.get("correlation")
    cardinality = context.get("cardinality")

    reasons = {
        "histogram": "A single numerical column is well suited to a histogram because it reveals the distribution and spread of values.",
        "kde_plot": "A KDE plot helps show the density pattern of a single numerical variable more smoothly than binned bars.",
        "box_plot": "A box plot is useful for showing spread, quartiles, and potential outliers in numerical data.",
        "bar_chart": "Categorical and numerical data are often easiest to compare with a bar chart because the category totals or averages are visually distinct.",
        "horizontal_bar_chart": "A horizontal bar chart is easier to read when category labels are numerous or long.",
        "violin_plot": "A violin plot compares the shape and spread of a numerical distribution across categories.",
        "scatter_plot": "Two numerical columns are best explored with a scatter plot because it exposes relationships, clusters, and outliers.",
        "regression_plot": "A regression plot adds a fitted trend line to show the overall relationship between two numerical variables.",
        "pair_plot": "A pair plot is effective when several numerical columns exist because it compares distributions and pairwise relationships together.",
        "heatmap": "A heatmap summarizes relationships across many numerical columns and helps spot strong positive or negative correlations quickly.",
        "line_chart": "Datetime and numerical data are usually best represented with a line chart to reveal trends and changes over time.",
        "area_chart": "An area chart emphasizes volume and trend over time when a numerical value is tracked against dates.",
        "count_plot": "When only categorical data is available, plotting category counts is the clearest way to compare frequency across groups.",
    }

    reason = reasons.get(
        chart_type,
        f"This chart fits the column combination {columns} based on the detected data types and available analysis context.",
    )

    if chart_type in {"scatter_plot", "regression_plot"} and isinstance(correlation, (int, float)):
        reason += f" The correlation between these columns is {correlation:.2f}, which indicates a meaningful relationship worth visualizing."

    if chart_type in {"bar_chart", "horizontal_bar_chart", "count_plot"} and isinstance(cardinality, int):
        if cardinality > DEFAULT_HIGH_CARDINALITY_THRESHOLD:
            reason += " The category count is high, so a horizontal layout helps reduce label crowding."

    if isinstance(row_count, int) and row_count >= DEFAULT_LARGE_DATASET_THRESHOLD:
        if chart_type in {"scatter_plot", "regression_plot"}:
            reason += " Because the dataset is large, this chart should preferably use sampling, transparency, or aggregation to avoid overplotting."
        elif chart_type in {"bar_chart", "horizontal_bar_chart", "line_chart", "area_chart"}:
            reason += " Because the dataset is large, aggregated summaries will be more readable than plotting every raw record."

    return reason


def _build_recommendation(
    chart_type: str,
    columns: list[str],
    priority_score: int,
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "chart_type": chart_type,
        "columns": columns,
        "reason": generate_chart_reasons(chart_type, columns, context),
        "priority_score": priority_score,
    }


def detect_chart_type(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, pd.DataFrame):
        from data_engine.analyzer import analyze_data

        analysis_result = analyze_data(df=data)
    elif isinstance(data, dict):
        analysis_result = data
    else:
        return []

    column_types = _column_types(analysis_result)
    numerical = column_types["numerical"]
    categorical = column_types["categorical"]
    datetime_cols = column_types["datetime"]
    correlation_matrix = analysis_result.get("correlation_matrix")
    row_count = _estimate_row_count(analysis_result)
    size_bucket = _dataset_size_bucket(analysis_result, row_count)
    cardinality = _category_cardinality(analysis_result)

    recommendations: list[dict[str, Any]] = []

    if not numerical and not categorical and not datetime_cols:
        return recommendations

    if len(numerical) == 1:
        num_col = numerical[0]
        recommendations.extend(
            [
                _build_recommendation("histogram", [num_col], 95, {"row_count": row_count}),
                _build_recommendation("kde_plot", [num_col], 90, {"row_count": row_count}),
                _build_recommendation("box_plot", [num_col], 88, {"row_count": row_count}),
            ]
        )

    if len(numerical) >= 2:
        primary_pair = numerical[:2]
        recommendations.extend(
            [
                _build_recommendation(
                    "scatter_plot",
                    primary_pair,
                    _adjust_priority("scatter_plot", 94, row_count, size_bucket),
                    {"row_count": row_count},
                ),
                _build_recommendation(
                    "regression_plot",
                    primary_pair,
                    _adjust_priority("regression_plot", 91, row_count, size_bucket),
                    {"row_count": row_count},
                ),
            ]
        )

    if len(numerical) > 2:
        recommendations.extend(
            [
                _build_recommendation(
                    "pair_plot",
                    numerical[: min(4, len(numerical))],
                    _adjust_priority("pair_plot", 89, row_count, size_bucket),
                    {"row_count": row_count},
                ),
                _build_recommendation(
                    "heatmap",
                    numerical,
                    _adjust_priority("heatmap", 93, row_count, size_bucket),
                    {"row_count": row_count},
                ),
            ]
        )

    if numerical and categorical:
        cat_col = categorical[0]
        num_col = numerical[0]
        cat_count = cardinality.get(cat_col)
        chart_type = (
            "horizontal_bar_chart"
            if (isinstance(cat_count, int) and cat_count > DEFAULT_HIGH_CARDINALITY_THRESHOLD)
            or (cat_count is None and _is_large_dataset(row_count, size_bucket))
            else "bar_chart"
        )
        base_score = 96 if chart_type == "bar_chart" else 92
        recommendations.extend(
            [
                _build_recommendation(
                    chart_type,
                    [cat_col, num_col],
                    _adjust_priority(chart_type, base_score, row_count, size_bucket, cat_count),
                    {"row_count": row_count, "cardinality": cat_count},
                ),
                _build_recommendation(
                    "box_plot",
                    [cat_col, num_col],
                    _adjust_priority("box_plot", 87, row_count, size_bucket, cat_count),
                    {"row_count": row_count, "cardinality": cat_count},
                ),
                _build_recommendation(
                    "violin_plot",
                    [cat_col, num_col],
                    _adjust_priority("violin_plot", 85, row_count, size_bucket, cat_count),
                    {"row_count": row_count, "cardinality": cat_count},
                ),
            ]
        )

    if datetime_cols and numerical:
        dt_col = _primary_datetime_column(datetime_cols)
        num_col = numerical[0]
        if dt_col:
            recommendations.extend(
                [
                    _build_recommendation(
                        "line_chart",
                        [dt_col, num_col],
                        _adjust_priority("line_chart", 98, row_count, size_bucket),
                        {"row_count": row_count},
                    ),
                    _build_recommendation(
                        "area_chart",
                        [dt_col, num_col],
                        _adjust_priority("area_chart", 86, row_count, size_bucket),
                        {"row_count": row_count},
                    ),
                ]
            )

    if categorical and not numerical:
        cat_col = categorical[0]
        cat_count = cardinality.get(cat_col)
        chart_type = (
            "horizontal_bar_chart"
            if (isinstance(cat_count, int) and cat_count > DEFAULT_HIGH_CARDINALITY_THRESHOLD)
            or (cat_count is None and _is_large_dataset(row_count, size_bucket))
            else "count_plot"
        )
        base_score = 84 if chart_type == "count_plot" else 88
        recommendations.append(
            _build_recommendation(
                chart_type,
                [cat_col],
                _adjust_priority(chart_type, base_score, row_count, size_bucket, cat_count),
                {"row_count": row_count, "cardinality": cat_count},
            )
        )

    correlation_pairs = get_correlation_pairs(correlation_matrix)
    for index, pair in enumerate(correlation_pairs):
        priority = 99 - index
        recommendations.append(
            _build_recommendation(
                "regression_plot",
                pair["columns"],
                _adjust_priority("regression_plot", priority, row_count, size_bucket),
                {"row_count": row_count, "correlation": pair["correlation"]},
            )
        )
        recommendations.append(
            _build_recommendation(
                "scatter_plot",
                pair["columns"],
                _adjust_priority("scatter_plot", priority - 1, row_count, size_bucket),
                {"row_count": row_count, "correlation": pair["correlation"]},
            )
        )

    return recommendations


def _deduplicate_recommendations(
    recommendations: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    deduplicated: dict[tuple[str, tuple[str, ...]], dict[str, Any]] = {}

    for recommendation in recommendations:
        key = (
            recommendation["chart_type"],
            tuple(recommendation.get("columns", [])),
        )
        current = deduplicated.get(key)

        if current is None or recommendation["priority_score"] > current["priority_score"]:
            deduplicated[key] = recommendation

    return list(deduplicated.values())


def recommend_charts(data: Any = None) -> dict[str, list[dict[str, Any]]]:
    """
    Recommend charts from either:
    - a pandas DataFrame
    - a precomputed analysis_result dictionary
    - None (auto-load latest CSV via analyzer)
    """
    if isinstance(data, pd.DataFrame) or data is None:
        from data_engine.analyzer import analyze_data

        analysis_result = analyze_data(df=data)
    elif isinstance(data, dict):
        analysis_result = data
    else:
        raise ValueError("recommend_charts expects a pandas DataFrame, analysis dict, or None.")

    if not isinstance(analysis_result, dict) or not analysis_result:
        return {"recommended_charts": []}

    recommendations = detect_chart_type(analysis_result)

    if not recommendations:
        return {"recommended_charts": []}

    deduplicated = _deduplicate_recommendations(recommendations)
    ranked = sorted(
        deduplicated,
        key=lambda item: (
            item["priority_score"],
            len(item.get("columns", [])),
            item.get("chart_type", ""),
            tuple(item.get("columns", [])),
        ),
        reverse=True,
    )

    return {
        "recommended_charts": ranked[:DEFAULT_MAX_RECOMMENDATIONS]
    }