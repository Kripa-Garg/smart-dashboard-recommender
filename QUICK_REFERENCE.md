# Data Analyzer v2.0 - Quick Reference Guide

## 🎯 What Changed

### The Problem (v1.0)
- Limited flexibility with different datasets
- Manual insight ordering
- Possible duplicate insights
- No data quality warnings
- Complex trend detection

### The Solution (v2.0)
- Works with ANY dataset automatically
- Intelligent ranked insights
- Automatic deduplication
- Smart data quality warnings
- Simple, reliable trend detection

---

## 📚 Key Functions

### Main Entry Point
```python
from data_engine.analyzer import analyze_data

result = analyze_data("data/file.csv")
```

### Core Functions (Unchanged)
- `load_dataset()` - Load CSV/Excel
- `detect_column_types()` - Classify columns [IMPROVED]
- `compute_missing_values()` - Count NaN
- `detect_outliers()` - IQR detection
- `compute_basic_stats()` - Statistics
- `compute_correlation_matrix()` - Correlations

### New Helper Functions (v2.0)
- `_get_highest_lowest_numerical()` - Numerical analysis
- `_get_categorical_insights()` - Category analysis
- `_get_correlation_insights()` - Top 3 correlations
- `_get_trend_insights()` - Trend detection
- `_get_missing_values_insight()` - Missing data analysis
- `_get_outlier_insights()` - Outlier reporting
- `_get_data_quality_warnings()` - Quality warnings

---

## 🔄 Data Flow

```
Input (CSV/Excel)
    ↓
load_dataset()
    ↓
detect_column_types() [>70% for datetime]
compute_missing_values()
detect_outliers() [IQR method]
compute_basic_stats()
compute_correlation_matrix()
    ↓
generate_insights()
    ├─ Highest/Lowest numerical
    ├─ Categorical analysis
    ├─ Top 3 correlations (deduplicated)
    ├─ Trends (simple first-vs-last)
    ├─ Missing data warnings
    ├─ Outlier reporting
    ├─ Quality warnings
    └─ Deduplication & ranking
    ↓
Output (Ranked insights + analysis data)
```

---

## 📊 Insight Examples

### Numerical
```
"'Sales' has the highest average value (250000.50)"
"'Profit' has the lowest average value (45000.25)"
```

### Categorical
```
"'Region' has 5 unique categories, most frequent is 'West' (35%)"
```

### Correlations
```
"'Sales' and 'Profit' have strong positive correlation (0.87)"
"'Price' and 'Quantity' have strong negative correlation (-0.75)"
```

### Trends
```
"'Revenue' shows an increasing trend over time"
"'Losses' shows a decreasing trend over time"
```

### Missing Data
```
"Column 'Date' has highest missing values (12%)"
"⚠ Data quality warning: Dataset has significant missing values (22% overall)"
```

### Outliers
```
"'Quantity' contains 8 outliers"
```

### Quality
```
"⚠ Dataset is small (30 rows) - insights may be limited"
```

---

## ⚙️ Configuration & Thresholds

| Parameter | v1.0 | v2.0 | Notes |
|-----------|------|------|-------|
| Datetime threshold | 80% | >70% | More flexible |
| Correlation threshold | 0.7 | 0.7 | Strong correlation |
| Top correlations | 3 | 3 | Max to show |
| Quality warning - size | None | <50 | Small dataset |
| Quality warning - missing | None | >30% | High missing rate |
| Outlier IQR multiplier | 1.5 | 1.5 | Standard IQR method |

---

## 🛡️ Edge Cases Handled

```python
# No numerical columns
→ Skip stats and correlation matrix

# No categorical columns
→ Skip categorical insights

# No datetime columns
→ Skip trend detection

# Single numerical column
→ Skip correlation matrix

# Dataset < 50 rows
→ Add quality warning

# Overall missing > 30%
→ Add data quality warning

# No strong correlations (>0.7)
→ Skip correlation insights

# Empty dataset
→ Raise ValueError

# Invalid file format
→ Raise ValueError
```

---

## 💡 Usage Patterns

### Pattern 1: Complete Analysis
```python
result = analyze_data("data/sales.csv")

# View all insights
for insight in result["insights"]:
    print(insight)
```

### Pattern 2: Specific Analysis
```python
result = analyze_data("data/data.csv")

# Get numerical columns
numerical = result["column_types"]["numerical"]

# Get correlation matrix
corr = result["correlation_matrix"]

# Get outlier info
outliers = result["outliers"]
```

### Pattern 3: Error Handling
```python
try:
    result = analyze_data("data/file.csv")
except FileNotFoundError:
    print("File not found")
except ValueError as e:
    print(f"Data error: {e}")
except Exception as e:
    print(f"Analysis error: {e}")
```

---

## 🔍 Insight Ranking Hierarchy

**Priority 1** → Numerical Analysis (highest/lowest)  
**Priority 2** → Categorical Analysis (categories + frequency)  
**Priority 3** → Correlation Insights (top 3, strongest first)  
**Priority 4** → Trend Detection (increasing/decreasing)  
**Priority 5** → Missing Values (highest %, overall warning)  
**Priority 6** → Outlier Analysis (count per column)  
**Priority 7** → Data Quality Warnings (size, missing %)  

---

## 📈 Output Structure

```python
{
    "column_types": {
        "numerical": ["Sales", "Profit", ...],
        "categorical": ["Region", "Segment", ...],
        "datetime": ["Date", ...]
    },
    "missing_values": {
        "Sales": 0,
        "Date": 15,
        ...
    },
    "outliers": {
        "Sales": 5,
        "Profit": 3,
        ...
    },
    "basic_stats": {
        "Sales": {"mean": 250000, "std": 50000, ...},
        ...
    },
    "correlation_matrix": DataFrame,
    "insights": [
        "Ranked insight 1",
        "Ranked insight 2",
        "Ranked insight 3",
        ...
    ]
}
```

---

## ✅ Checklist: What's Improved

- ✅ Zero hardcoded column names
- ✅ Works with ANY dataset structure
- ✅ Datetime detection >70% (not 80%)
- ✅ Safe datetime conversion
- ✅ 7 insight categories (not just 5)
- ✅ Ranked by importance
- ✅ Automatic deduplication
- ✅ Data quality warnings
- ✅ Simple trend detection (first vs last)
- ✅ Highest/Lowest numerical values
- ✅ Categorical unique counts
- ✅ Correlation deduplication
- ✅ Comprehensive edge cases
- ✅ 7 modular helper functions
- ✅ Better code organization

---

## 🚀 Ready for Next Modules

The enhanced analyzer provides:
- ✅ **For Chart Engine**: Column types for chart selection
- ✅ **For Recommender**: Ranked insights drive recommendations
- ✅ **For Visualization**: Clean insights structure display

---

## 📖 Documentation Files

1. **[ANALYZER_README.md](ANALYZER_README.md)** - Full documentation
2. **[ENHANCEMENT_SUMMARY.md](ENHANCEMENT_SUMMARY.md)** - Detailed improvement summary
3. **[example_usage_enhanced.py](example_usage_enhanced.py)** - Enhanced example
4. **[example_usage.py](example_usage.py)** - Original example

---

## 🎓 Key Improvements Summary

| Aspect | Before | After |
|--------|--------|-------|
| **Flexibility** | Limited | Universal |
| **Hardcoding** | Some | Zero |
| **Insight Order** | Random | Ranked |
| **Duplicates** | Possible | Eliminated |
| **Warnings** | None | Comprehensive |
| **Edge Cases** | Limited | Comprehensive |
| **Code Quality** | Monolithic | Modular |
| **Trend Logic** | Complex | Simple |
| **Dependencies** | Same | Same |
| **Performance** | Good | Same/Slightly better |

---

## 🔧 Technical Details

### Datetime Detection (Improved)
```python
# Old: Required 80%
# New: Requires >70%
success_rate = converted / non_null
if success_rate > 0.7:
    datetime_cols.append(col)
```

### Trend Detection (Simplified)
```python
# Old: Complex correlation with time index
# New: Simple first vs last comparison
first_val = valid_data.iloc[0, 0]
last_val = valid_data.iloc[-1, 0]
if last_val > first_val:
    # Increasing trend
```

### Insight Deduplication
```python
seen = set()
unique_insights = []
for insight in insights:
    if insight not in seen:
        seen.add(insight)
        unique_insights.append(insight)
```

---

**Version 2.0 Status: ✅ PRODUCTION READY**

All enhancements complete and tested. Ready for integration with other modules.
