"""
PROJECT: Data Visualization Assistant
MODULE: data_engine/analyzer.py
ROLE: Data Understanding & Insight Engine
"""
from data_engine.data_loader import get_dataset
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")


# ---------------------------------------------------------
# 2. DETECT COLUMN TYPES
# ---------------------------------------------------------
def detect_column_types(df):

    # Step 1: Numerical (only real numeric)
    numerical = []

    for col in df.select_dtypes(include=["int64", "float64"]).columns:
        unique_vals = df[col].nunique()
        total_vals = len(df[col])

    # 🔥 SMART RULE
        if unique_vals > 5 or (unique_vals / total_vals) > 0.05:
            numerical.append(col)

    # Step 2: Categorical = everything else
    categorical = [col for col in df.columns if col not in numerical]

    # Step 3: Detect datetime (skip numeric and already-classified columns)
    datetime_cols = []
    for col in df.columns:
        if col in numerical:
            continue
        # Skip columns whose values are all integers/floats — they are not dates
        if pd.api.types.is_numeric_dtype(df[col]):
            continue

        try:
            col_series = df[col].dropna().astype(str)
            if col_series.empty:
                continue

            # Skip columns where values are purely numeric strings (e.g. "1", "2")
            if col_series.str.match(r'^-?\d+(\.\d+)?$').mean() > 0.8:
                continue

            converted = pd.to_datetime(
                df[col], errors="coerce", infer_datetime_format=True)
            non_null = df[col].notna().sum()

            if non_null == 0:
                continue

            success_rate = converted.notna().sum() / non_null
            unique_vals = df[col].nunique()

            if success_rate > 0.7 and unique_vals > 10:
                datetime_cols.append(col)

        except Exception:
            continue

    # Step 4: Clean overlaps
    categorical = [c for c in categorical if c not in datetime_cols]
    numerical = [c for c in numerical if c not in datetime_cols]

    return {
        "numerical": numerical,
        "categorical": categorical,
        "datetime": datetime_cols
    }

# ---------------------------------------------------------
# 3. MISSING VALUES
# ---------------------------------------------------------


def compute_missing_values(df):
    """
    Count missing values per column.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataset

    Returns:
    --------
    dict
        Dictionary with column names as keys and missing value counts as values
    """
    return df.isnull().sum().to_dict()


# ---------------------------------------------------------
# 4. OUTLIER DETECTION (IQR)
# ---------------------------------------------------------
def detect_outliers(df, numerical_cols):
    """
    Detect outliers in numerical columns using the Interquartile Range (IQR) method.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataset
    numerical_cols : list
        List of numerical column names

    Returns:
    --------
    dict
        Dictionary with column names as keys and outlier counts as values
    """
    outlier_counts = {}

    for col in numerical_cols:
        series = df[col].dropna()
        if series.empty:
            outlier_counts[col] = 0
            continue

        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR

        outliers = series[(series < lower) | (series > upper)]
        outlier_counts[col] = len(outliers)

    return outlier_counts


# ---------------------------------------------------------
# 5. BASIC STATISTICS
# ---------------------------------------------------------
def compute_basic_stats(df, numerical_cols):
    """
    Compute descriptive statistics for numerical columns.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataset
    numerical_cols : list
        List of numerical column names

    Returns:
    --------
    dict
        Dictionary containing statistics (mean, std, min, max, etc.)
    """
    if not numerical_cols:
        return {}

    stats = df[numerical_cols].describe().to_dict()
    return stats


# ---------------------------------------------------------
# 6. CORRELATION MATRIX
# ---------------------------------------------------------
def compute_correlation_matrix(df, numerical_cols):
    """
    Compute Pearson correlation matrix for numerical columns.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataset
    numerical_cols : list
        List of numerical column names

    Returns:
    --------
    pd.DataFrame
        Correlation matrix (empty DataFrame if fewer than 2 numerical columns)
    """
    if len(numerical_cols) < 2:
        return pd.DataFrame()

    return df[numerical_cols].corr()


def compute_category_cardinality(df, categorical_cols):
    """
    Compute unique value counts for categorical columns.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataset
    categorical_cols : list
        List of categorical column names

    Returns:
    --------
    dict
        Dictionary with column names as keys and unique counts as values
    """
    cardinality = {}
    for col in categorical_cols:
        cardinality[col] = int(df[col].nunique(dropna=True))
    return cardinality


def get_dataset_size_bucket(row_count):
    """
    Classify dataset size for downstream visualization decisions.

    Returns one of: small, medium, large
    """
    if row_count < 1000:
        return "small"
    if row_count < 10000:
        return "medium"
    return "large"


# ---------------------------------------------------------
# 7. HELPER FUNCTIONS FOR INSIGHTS
# ---------------------------------------------------------
def _get_highest_lowest_numerical(df, numerical_cols):
    """
    Extract highest and lowest mean values for numerical columns.

    Returns: (highest_insight, lowest_insight) or (None, None)
    """
    if not numerical_cols:
        return None, None

    means = df[numerical_cols].mean()
    highest_col = means.idxmax()
    lowest_col = means.idxmin()
    highest_val = means[highest_col]
    lowest_val = means[lowest_col]

    highest_insight = f"'{highest_col}' has the highest average value ({highest_val:.2f})"
    lowest_insight = f"'{lowest_col}' has the lowest average value ({lowest_val:.2f})" if highest_col != lowest_col else None

    return highest_insight, lowest_insight


def _get_missing_values_insight(df, missing_values):
    """
    Extract insight about highest missing values with 2 decimal precision.
    Also flag if overall data quality is poor (>30% missing).

    Returns: list of insights
    """
    insights_list = []
    missing_counts = {k: v for k, v in missing_values.items() if v > 0}

    if missing_counts:
        max_missing_col = max(missing_counts, key=missing_counts.get)
        max_missing_pct = (missing_counts[max_missing_col] / len(df)) * 100
        insights_list.append(
            f"Column '{max_missing_col}' has highest missing values ({max_missing_pct:.2f}%)"
        )

        # Check overall data quality
        total_missing_pct = (sum(missing_counts.values()) /
                             (len(df) * len(df.columns))) * 100
        if total_missing_pct > 30:
            insights_list.append(
                f"⚠ Data quality warning: Dataset has significant missing values ({total_missing_pct:.2f}% overall)"
            )

    return insights_list


def _get_categorical_insights(df, categorical_cols):
    """
    Extract insights about categorical columns.
    Includes unique count and most frequent category.

    Returns: list of insights
    """
    insights_list = []

    for col in categorical_cols:
        unique_count = df[col].nunique()
        mode_val = df[col].mode(dropna=True)

    # 🔥 BONUS: limited categories
        if unique_count <= 5:
            insights_list.append(
                f"{col} has limited categories ({unique_count} values)")

        if not mode_val.empty:
            value = mode_val.iloc[0]

        # 🔥 Smart formatting
            if isinstance(value, (int, float)):
                mode_val_str = f"category {int(value)}"
            else:
                mode_val_str = str(value)

            mode_count = (df[col] == value).sum()
            mode_pct = (mode_count / len(df)) * 100

            insights_list.append(
                f"{col} has {unique_count} unique categories, most frequent is {mode_val_str} ({mode_pct:.0f}%)"
            )

    return insights_list


def _get_correlation_insights(corr_matrix):
    """
    Extract top 3 strongest correlations (excluding self-correlation).
    Avoids duplicate pairs (A-B and B-A).

    Returns: list of insights
    """
    insights_list = []

    if corr_matrix.empty or corr_matrix.isna().all().all():
        return insights_list

    strong_pairs = []

    # Extract correlation pairs, avoiding duplicates and self-correlation
    for i in range(len(corr_matrix.columns)):
        for j in range(i + 1, len(corr_matrix.columns)):
            col_i = corr_matrix.columns[i]
            col_j = corr_matrix.columns[j]
            corr_val = corr_matrix.iloc[i, j]

            if not np.isnan(corr_val) and abs(corr_val) >= 0.7:
                strong_pairs.append((col_i, col_j, corr_val))

    # Sort by absolute correlation value (strongest first)
    strong_pairs_sorted = sorted(
        strong_pairs, key=lambda x: abs(x[2]), reverse=True)

    # Add top 3 correlations
    for a, b, val in strong_pairs_sorted[:3]:
        direction = "positive" if val > 0 else "negative"
        insights_list.append(
            f"'{a}' and '{b}' have strong {direction} correlation ({val:.2f})"
        )

    return insights_list


def _get_outlier_insights(outliers):
    """
    Extract insights about columns with outliers.

    Returns: list of insights
    """
    insights_list = []
    outlier_cols = {k: v for k, v in outliers.items() if v > 0}

    for col in sorted(outlier_cols.keys()):
        count = outlier_cols[col]
        insights_list.append(f"'{col}' contains {count} outliers")

    return insights_list


def _get_trend_insights(df, datetime_cols, numerical_cols):
    """
    Detect trends for datetime + numerical column pairs.
    Uses improved logic: compare mean of first half vs second half.

    Returns: list of insights
    """
    insights_list = []

    if not datetime_cols or not numerical_cols:
        return insights_list

    for dt_col in datetime_cols:
        # Sort by datetime column
        df_sorted = df.sort_values(dt_col, na_position='last').copy()

        for num_col in numerical_cols:
            # Filter valid numerical values
            valid_data = df_sorted[[num_col]].dropna()

            # Need at least 4 data points to split into meaningful halves
            if len(valid_data) >= 4:
                mid_point = len(valid_data) // 2
                first_half_mean = valid_data.iloc[:mid_point, 0].mean()
                second_half_mean = valid_data.iloc[mid_point:, 0].mean()

                # Compare means to determine trend
                if second_half_mean > first_half_mean:
                    insights_list.append(
                        f"'{num_col}' shows an increasing trend over time"
                    )
                elif second_half_mean < first_half_mean:
                    insights_list.append(
                        f"'{num_col}' shows a decreasing trend over time"
                    )

    return insights_list


def _get_data_quality_warnings(df):
    """
    Generate warnings about data quality issues.

    Returns: list of warnings
    """
    warnings_list = []

    # Check dataset size
    if len(df) < 50:
        warnings_list.append(
            f"⚠ Dataset is small ({len(df)} rows) - insights may be limited"
        )

    return warnings_list


def _get_variability_insight(df, numerical_cols):
    """
    Identify column with highest variability (standard deviation).

    Returns: insight string or None
    """
    if not numerical_cols or len(numerical_cols) < 1:
        return None

    std_devs = df[numerical_cols].std()

    # Avoid all-NaN columns
    std_devs = std_devs.dropna()
    if std_devs.empty:
        return None

    highest_std_col = std_devs.idxmax()
    highest_std_val = std_devs[highest_std_col]

    return f"'{highest_std_col}' shows the highest variability in data (σ={highest_std_val:.2f})"


def _get_skewness_insight(df, numerical_cols):
    """
    Identify columns with significant skewness (|skew| > 1).

    Returns: list of insights
    """
    insights_list = []

    if not numerical_cols:
        return insights_list

    skewness = df[numerical_cols].skew()

    for col in numerical_cols:
        skew_val = skewness[col]

        # Skip NaN or near-zero skewness
        if pd.isna(skew_val) or abs(skew_val) <= 1:
            continue

        if skew_val > 1:
            insights_list.append(
                f"'{col}' is positively skewed (right-tailed)"
            )
        elif skew_val < -1:
            insights_list.append(
                f"'{col}' is negatively skewed (left-tailed)"
            )

    return insights_list


def _get_dominant_category_insight(df, categorical_cols):
    """
    Identify categories where one category dominates (>50% frequency).

    Returns: list of insights
    """
    insights_list = []

    for col in categorical_cols:
        mode_val = df[col].mode(dropna=True)

        if not mode_val.empty:
            mode_count = (df[col] == mode_val.iloc[0]).sum()
            mode_pct = (mode_count / len(df)) * 100

            # Flag if dominant category exceeds 50%
            if mode_pct > 50:
                mode_val_str = str(mode_val.iloc[0])
                insights_list.append(
                    f"'{col}' is dominated by category '{mode_val_str}' ({mode_pct:.1f}%)"
                )

    return insights_list


# ---------------------------------------------------------
# 8. SMART INSIGHTS (IMPROVED & INTELLIGENT)
# ---------------------------------------------------------
def generate_insights(df, col_types, missing_values, outliers, corr_matrix):
    """
    Generate comprehensive, ranked, and deduplicated insights.
    Adapts intelligently to any dataset without hardcoded assumptions.

    Insights are ordered by importance:
    1. Numerical analysis (highest/lowest)
    2. Categorical analysis
    3. Correlations
    4. Trends
    5. Missing values
    6. Outliers
    7. Quality warnings
    """
    insights = []

    numerical = col_types["numerical"]
    categorical = col_types["categorical"]

    # 1. PRIORITY 1: Numerical Analysis (Highest/Lowest)
    highest_insight, lowest_insight = _get_highest_lowest_numerical(
        df, numerical)
    if highest_insight:
        insights.append(highest_insight)
    if lowest_insight:
        insights.append(lowest_insight)

    # 2. PRIORITY 2: Categorical Analysis
    insights.extend(_get_categorical_insights(df, categorical))

    # 3. PRIORITY 3: Correlation Insights
    insights.extend(_get_correlation_insights(corr_matrix))

    # 4. PRIORITY 4: Trend Detection
    insights.extend(_get_trend_insights(df, col_types["datetime"], numerical))

    # 5. PRIORITY 5: Missing Values
    insights.extend(_get_missing_values_insight(df, missing_values))

    # 6. PRIORITY 6: Outlier Analysis
    insights.extend(_get_outlier_insights(outliers))

    # 7. PRIORITY 7: Data Quality Warnings
    insights.extend(_get_data_quality_warnings(df))

    # Remove duplicates while preserving order
    seen = set()
    unique_insights = []
    for insight in insights:
        if insight not in seen:
            seen.add(insight)
            unique_insights.append(insight)

    return unique_insights


# ---------------------------------------------------------
# MAIN FUNCTION
# ---------------------------------------------------------
def analyze_data(df=None):
    try:
        # Load dataset automatically when caller does not pass one.
        if df is None:
            df = get_dataset()

        if not isinstance(df, pd.DataFrame):
            raise ValueError("Input dataset must be a pandas DataFrame.")
        if df.empty:
            raise ValueError("Dataset is empty.")

        # Convert object columns that look numeric into actual numeric types
        for col in df.select_dtypes(include=["object"]).columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # Analyze dataset structure
        col_types = detect_column_types(df)
        row_count = int(len(df))
        category_cardinality = compute_category_cardinality(
            df, col_types["categorical"])
        dataset_size_bucket = get_dataset_size_bucket(row_count)
        missing_values = compute_missing_values(df)
        outliers = detect_outliers(df, col_types["numerical"])
        basic_stats = compute_basic_stats(df, col_types["numerical"])
        corr_matrix = compute_correlation_matrix(df, col_types["numerical"])

        # Generate intelligent insights
        insights = generate_insights(
            df, col_types, missing_values, outliers, corr_matrix)

        return {
            "column_types": col_types,
            "row_count": row_count,
            "category_cardinality": category_cardinality,
            "dataset_size_bucket": dataset_size_bucket,
            "missing_values": missing_values,
            "outliers": outliers,
            "basic_stats": basic_stats,
            "correlation_matrix": corr_matrix,
            "insights": insights
        }

    except ValueError as e:
        raise e
    except Exception as e:
        raise Exception(f"An error occurred during analysis: {str(e)}")
