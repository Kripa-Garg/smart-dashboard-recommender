"""
PROJECT: Data Visualization Assistant
SCRIPT: run_pipeline.py

Runs:
1. analyze_data()
2. Displays column types + insights
3. Runs recommend_charts()
4. Displays chart recommendations

Works for ANY dataset placed in /data folder
"""

from data_engine.analyzer import analyze_data
from chart_engine.recommender import recommend_charts

DIVIDER = "=" * 70


def run_pipeline():
    print(DIVIDER)
    print("🚀 DATA VISUALIZATION ASSISTANT — FULL PIPELINE")
    print(DIVIDER)

    try:
        # ---------------- ANALYSIS ----------------
        analysis = analyze_data()

        print("\n📂 Dataset auto-detected from /data folder")

        # ---------------- BASIC INFO ----------------
        print(f"\n📊 DATASET SUMMARY")
        print("-" * 70)
        print(f"Rows            : {analysis.get('row_count')}")
        print(f"Size bucket     : {analysis.get('dataset_size_bucket')}")

        col_types = analysis.get("column_types", {})
        print(f"Numerical cols  : {col_types.get('numerical', [])}")
        print(f"Categorical cols: {col_types.get('categorical', [])}")
        print(f"Datetime cols   : {col_types.get('datetime', [])}")

        print(f"\nCategory cardinality: {analysis.get('category_cardinality', {})}")

        # ---------------- INSIGHTS ----------------
        print(f"\n📈 INSIGHTS")
        print("-" * 70)

        insights = analysis.get("insights", [])

        if insights:
            for i, insight in enumerate(insights, 1):
                print(f"{i}. {insight}")
        else:
            print("No insights generated.")

        # ---------------- RECOMMENDATIONS ----------------
        print(f"\n📊 CHART RECOMMENDATIONS")
        print("-" * 70)

        result = recommend_charts(analysis)
        charts = result.get("recommended_charts", [])

        if not charts:
            print("No chart recommendations available.")
            return

        for rank, chart in enumerate(charts, 1):
            print(f"\n[{rank}] {chart['chart_type'].upper().replace('_', ' ')}")
            print(f"Columns       : {chart.get('columns')}")
            print(f"Priority Score: {chart.get('priority_score')}")
            print(f"Reason        : {chart.get('reason')}")

        print("\n✅ Pipeline executed successfully")

    except Exception as e:
        print("\n❌ ERROR OCCURRED")
        print(str(e))


# ---------------- RUN ----------------
if __name__ == "__main__":
    run_pipeline()