# Data Analysis Module Documentation (Enhanced)

## Overview
The `analyzer.py` module provides an **intelligent data analysis engine** that processes ANY dataset automatically and generates meaningful, ranked insights without hardcoded assumptions.

## ✨ Key Improvements (v2.0)

### 1. **Universal Dataset Handling**
- ✅ NO hardcoded column names anywhere
- ✅ Works with ANY dataset structure
- ✅ Dynamically adapts to column types
- ✅ Safe handling of edge cases

### 2. **Intelligent Column Type Detection**
- ✅ Improved datetime detection (>70% conversion threshold vs. hardcoded 80%)
- ✅ Safe datetime conversion (doesn't corrupt original data)
- ✅ Robust numerical/categorical classification

### 3. **Enhanced Insight Generation** (MAJOR UPDATE)
The system now generates 7 categories of insights, ranked by importance:

#### A. **Numerical Analysis (Highest/Lowest)**
```
✓ Highest average value: "X has the highest average value (Y.YY)"
✓ Lowest average value: "Z has the lowest average value (Y.YY)"
```

#### B. **Categorical Analysis**
```
✓ Unique categories + most frequent
✓ Format: "Column X has N unique categories, most frequent is Y (Z%)"
```

#### C. **Correlation Insights**
```
✓ Top 3 strongest correlations (|r| ≥ 0.7)
✓ No duplicate pairs (A-B only, not B-A)
✓ Direction labeled (positive/negative)
✓ Format: "X and Y have strong positive/negative correlation (0.87)"
```

#### D. **Trend Detection**
```
✓ Simple logic: last_value > first_value = increasing trend
✓ Works with datetime + numerical pairs
✓ Format: "Column X shows an increasing/decreasing trend over time"
```

#### E. **Missing Values Analysis**
```
✓ Column with highest missing values (with %)
✓ Overall data quality flag if >30% missing globally
✓ Format: "Column X has highest missing values (Y%)"
```

#### F. **Outlier Analysis**
```
✓ IQR-based outlier detection
✓ Reports count per column
✓ Format: "Column X contains N outliers"
```

#### G. **Data Quality Warnings**
```
✓ Small dataset warning (<50 rows)
✓ High missing data warning (>30%)
✓ Format: "⚠ Dataset is small (N rows) - insights may be limited"
```

### 4. **Insight Ranking & Deduplication**
- ✅ Insights ordered by importance (not random)
- ✅ Duplicate insights removed automatically
- ✅ Clean, focused output

### 5. **Edge Case Handling**
| Scenario | Behavior |
|----------|----------|
| No numerical columns | Skips stats & correlation safely |
| No categorical columns | Skips categorical insights |
| No datetime columns | Skips trend detection |
| Single numerical column | Skips correlation matrix |
| Dataset < 50 rows | Adds quality warning |
| No correlations > 0.7 | Skips correlation insights |
| All missing values | Returns 0 outliers |
| Empty dataset | Returns meaningful error |

---

## Feature List

### Core Functions

#### `analyze_data(file_path)`
**Main entry point - works with ANY dataset.**

```python
result = analyze_data("data/sales_data.csv")
```

**Returns:**
```python
{
    "column_types": {
        "numerical": ["Sales", "Profit", "Quantity"],
        "categorical": ["Region", "Segment"],
        "datetime": ["Date"]
    },
    "missing_values": {...},
    "outliers": {...},
    "basic_stats": {...},
    "correlation_matrix": DataFrame,
    "insights": [
        "'Sales' has the highest average value (250000.50)",
        "'Profit' has the lowest average value (45000.25)",
        "'Region' has 5 unique categories, most frequent is 'West' (35%)",
        "'Sales' and 'Profit' have strong positive correlation (0.87)",
        "'Sales' shows an increasing trend over time",
        "Column 'Discount' has highest missing values (8%)",
        "'Quantity' contains 12 outliers",
        "⚠ Data quality warning: Dataset has significant missing values (22% overall)"
    ]
}
```

### Helper Functions

#### `load_dataset(file_path)`
- Supports CSV and Excel formats
- Validates file existence
- Detects empty datasets

#### `detect_column_types(df)`
- Auto-detects numerical, categorical, datetime
- >70% datetime conversion threshold
- Safe, non-destructive conversion

#### `compute_missing_values(df)`
- Counts NaN per column

#### `detect_outliers(df, numerical_cols)`
- IQR-based detection: [Q1 - 1.5×IQR, Q3 + 1.5×IQR]
- Numerical columns only

#### `compute_basic_stats(df, numerical_cols)`
- Mean, std, min, quantiles, max

#### `compute_correlation_matrix(df, numerical_cols)`
- Pearson correlation
- Returns empty if < 2 numerical columns

#### `generate_insights(df, col_types, missing_values, outliers, corr_matrix)`
- **NEW**: Intelligent, ranked insight generation
- **NEW**: Deduplication
- **NEW**: 7 insight categories
- **NEW**: Quality warnings

---

## Usage Examples

### Example 1: Sales Dataset Analysis
```python
from data_engine.analyzer import analyze_data

result = analyze_data("data/sales.csv")

# View insights in order
for i, insight in enumerate(result["insights"], 1):
    print(f"{i}. {insight}")

# Output:
# 1. 'Sales' has the highest average value (250000.50)
# 2. 'Profit' has the lowest average value (45000.25)
# 3. 'Region' has 5 unique categories, most frequent is 'West' (35%)
# 4. 'Sales' and 'Profit' have strong positive correlation (0.87)
# 5. 'Sales' shows an increasing trend over time
# 6. Column 'Year' has highest missing values (5%)
# 7. 'Quantity' contains 8 outliers
```

### Example 2: Working with Small Datasets
```python
result = analyze_data("data/small_dataset.csv")

# Includes automatic warnings
# "⚠ Dataset is small (30 rows) - insights may be limited"
```

### Example 3: Extract Specific Analysis
```python
result = analyze_data("data/data.csv")

# Get only numerical columns
print(result["column_types"]["numerical"])

# Get correlation matrix
print(result["correlation_matrix"])

# Get outlier information
print(result["outliers"])
```

---

## Comparison: Before vs After

| Feature | v1.0 | v2.0 |
|---------|------|------|
| Dataset Flexibility | Limited | ANY dataset ✓ |
| Insight Ranking | No | Yes ✓ |
| Duplicate Handling | No | Yes ✓ |
| Highest/Lowest | Highest only | Both ✓ |
| Categorical Details | Basic | Count + frequency ✓ |
| Trend Detection | Complex | Simple & reliable ✓ |
| Data Quality Warnings | No | Yes ✓ |
| Datetime Threshold | 80% (hardcoded) | >70% (configurable) ✓ |
| Edge Cases | Limited | Comprehensive ✓ |
| Code Organization | Monolithic | Modular (helpers) ✓ |

---

## Dependencies
- `pandas` ≥ 1.0
- `numpy` ≥ 1.18
- `pathlib` (standard library)

---

## Best Practices

### Input Data
- Use datasets with mixed types (numerical, categorical, dates)
- Include some missing values (realistic)
- CSV or Excel format only

### Interpreting Insights
1. Read insights in order (ranked by importance)
2. Watch for ⚠ warnings (data quality issues)
3. Correlations >0.7 are significant
4. Outliers detected using IQR method

### For Next Modules
The output is designed for visualization:
- `insights` → text-based reporting
- `column_types` → chart type selection
- `correlation_matrix` → heatmap visualization
- `basic_stats` → statistical displays

---

## Error Handling

```python
from data_engine.analyzer import analyze_data

try:
    result = analyze_data("nonexistent.csv")
except FileNotFoundError as e:
    print(f"File not found: {e}")
except ValueError as e:
    print(f"Invalid data: {e}")
except Exception as e:
    print(f"Analysis error: {e}")
```

---

## Version History

**v2.0** - Intelligent auto-adaptive system with ranked insights and zero hardcoding  
**v1.0** - Initial release with basic features
