"""
Example usage of the analyzer module from data_engine.

This demonstrates how to use analyze_data() function to perform
comprehensive analysis on a dataset.
"""

from data_engine.analyzer import analyze_data
import json


def main():
    """Run analysis on auto-detected dataset."""
    
    try:
        # Analyze the latest dataset found in data folder.
        result = analyze_data()
        
        # Display column types
        print("\n" + "="*60)
        print("COLUMN TYPES")
        print("="*60)
        print(f"Numerical columns: {result['column_types']['numerical']}")
        print(f"Categorical columns: {result['column_types']['categorical']}")
        print(f"DateTime columns: {result['column_types']['datetime']}")
        
        # Display missing values summary
        print("\n" + "="*60)
        print("MISSING VALUES SUMMARY")
        print("="*60)
        for col, count in result['missing_values'].items():
            if count > 0:
                pct = (count / 100) * 100  # Assuming 100 rows for illustration
                print(f"  {col}: {count} missing")
        
        # Display outliers
        print("\n" + "="*60)
        print("OUTLIER DETECTION (IQR Method)")
        print("="*60)
        for col, count in result['outliers'].items():
            if count > 0:
                print(f"  {col}: {count} outliers")
        
        # Display basic statistics
        print("\n" + "="*60)
        print("BASIC STATISTICS (Numerical Columns)")
        print("="*60)
        if result['basic_stats']:
            for col, stats in result['basic_stats'].items():
                print(f"\n  {col}:")
                print(f"    Mean: {stats.get('mean', 'N/A'):.2f}")
                print(f"    Std Dev: {stats.get('std', 'N/A'):.2f}")
                print(f"    Min: {stats.get('min', 'N/A'):.2f}")
                print(f"    Max: {stats.get('max', 'N/A'):.2f}")
        
        # Display correlation matrix
        print("\n" + "="*60)
        print("CORRELATION MATRIX")
        print("="*60)
        if not result['correlation_matrix'].empty:
            print(result['correlation_matrix'].to_string())
        else:
            print("  No correlations to compute (less than 2 numerical columns)")
        
        # Display insights
        print("\n" + "="*60)
        print("SMART INSIGHTS")
        print("="*60)
        if result['insights']:
            for i, insight in enumerate(result['insights'], 1):
                print(f"  {i}. {insight}")
        else:
            print("  No insights generated")
        
        print("\n" + "="*60)
    
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
