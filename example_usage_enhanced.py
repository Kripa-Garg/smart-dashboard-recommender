"""
Example usage of the ENHANCED analyzer module from data_engine.

This demonstrates the INTELLIGENT features of analyze_data() function:
- Works with ANY dataset structure
- Generates ranked insights
- Provides data quality warnings
- No hardcoded column assumptions
"""

from data_engine.analyzer import analyze_data
import json


def main():
    """Run intelligent analysis on auto-detected dataset."""
    
    try:
        # Analyze latest dataset from data folder (works with ANY structure)
        result = analyze_data()
        
        # Display column types detected
        print("\n" + "="*70)
        print("COLUMN TYPE DETECTION")
        print("="*70)
        print(f"✓ Numerical columns: {result['column_types']['numerical']}")
        print(f"✓ Categorical columns: {result['column_types']['categorical']}")
        print(f"✓ DateTime columns: {result['column_types']['datetime']}")
        
        # Display missing values analysis
        print("\n" + "="*70)
        print("MISSING VALUES ANALYSIS")
        print("="*70)
        missing = result['missing_values']
        if missing:
            for col, count in sorted(missing.items(), key=lambda x: x[1], reverse=True):
                if count > 0:
                    pct = (count / 100) * 100  # Assuming 100 rows
                    print(f"  {col}: {count} missing values")
        else:
            print("  No missing values detected")
        
        # Display outliers
        print("\n" + "="*70)
        print("OUTLIER DETECTION (IQR Method)")
        print("="*70)
        outliers = result['outliers']
        if outliers:
            for col, count in sorted(outliers.items(), reverse=True):
                if count > 0:
                    print(f"  {col}: {count} outliers")
                else:
                    print(f"  {col}: No outliers")
        else:
            print("  No numerical columns to analyze")
        
        # Display basic statistics
        print("\n" + "="*70)
        print("BASIC STATISTICS (Numerical Columns)")
        print("="*70)
        stats = result['basic_stats']
        if stats:
            for col, col_stats in stats.items():
                print(f"\n  {col}:")
                print(f"    Mean: {col_stats.get('mean', 'N/A'):.2f}")
                print(f"    Std Dev: {col_stats.get('std', 'N/A'):.2f}")
                print(f"    Min: {col_stats.get('min', 'N/A'):.2f}")
                print(f"    Max: {col_stats.get('max', 'N/A'):.2f}")
        else:
            print("  No numerical columns to analyze")
        
        # Display correlation matrix
        print("\n" + "="*70)
        print("CORRELATION MATRIX")
        print("="*70)
        corr_matrix = result['correlation_matrix']
        if not corr_matrix.empty:
            print(corr_matrix.to_string())
        else:
            print("  No correlations to compute (fewer than 2 numerical columns)")
        
        # Display INTELLIGENT INSIGHTS (ranked by importance)
        print("\n" + "="*70)
        print("🧠 INTELLIGENT INSIGHTS (RANKED BY IMPORTANCE)")
        print("="*70)
        insights = result['insights']
        if insights:
            for i, insight in enumerate(insights, 1):
                # Add emoji for different insight types
                if "highest" in insight.lower():
                    icon = "📈"
                elif "lowest" in insight.lower():
                    icon = "📉"
                elif "correlation" in insight.lower():
                    icon = "🔗"
                elif "trend" in insight.lower():
                    icon = "📊"
                elif "warning" in insight or "⚠" in insight:
                    icon = "⚠️ "
                elif "outliers" in insight.lower():
                    icon = "🎯"
                elif "categories" in insight.lower():
                    icon = "📂"
                elif "missing" in insight.lower():
                    icon = "❌"
                else:
                    icon = "•"
                
                print(f"  {i}. {icon} {insight}")
        else:
            print("  No insights generated (empty dataset or unsupported format)")
        
        print("\n" + "="*70)
        print("✅ Analysis complete!")
        print("="*70)
    
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
    except ValueError as e:
        print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")


if __name__ == "__main__":
    main()
