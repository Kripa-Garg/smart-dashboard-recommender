import os
import matplotlib.pyplot as plt
import seaborn as sns

# Set global style
sns.set_style("whitegrid")
sns.set_palette("deep")


def generate_visualizations(df, recommendations, save_path="static"):
    """
    Generates charts based on recommendations.

    Parameters:
    - df: pandas DataFrame
    - recommendations: list of dicts
    - save_path: folder to save images

    Returns:
    - list of saved chart paths
    """

    # Create folder if not exists
    if not os.path.exists(save_path):
        os.makedirs(save_path)

    saved_charts = []

    for i, rec in enumerate(recommendations):
        chart_type = rec.get("chart_type")
        cols = rec.get("columns")

        try:
            plt.figure(figsize=(6, 4))

            # 📊 Histogram
            if chart_type == "histogram":
                sns.histplot(df[cols[0]], kde=True)

            # 📊 Bar Chart
            elif chart_type == "bar":
                sns.barplot(x=df[cols[0]], y=df[cols[1]])

            # 📊 Scatter Plot
            elif chart_type == "scatter":
                sns.scatterplot(x=df[cols[0]], y=df[cols[1]])

            # 📊 Line Chart
            elif chart_type == "line":
                sns.lineplot(x=df[cols[0]], y=df[cols[1]])

            # ✅ NEW: Scatter Plot (from recommender)
            elif chart_type == "scatter_plot":
                sns.scatterplot(x=df[cols[0]], y=df[cols[1]])

            # ✅ NEW: Regression Plot
            elif chart_type == "regression_plot":
                sns.regplot(x=df[cols[0]], y=df[cols[1]])

            else:
                print(f"Unsupported chart type: {chart_type}")
                continue

            # 🎨 Styling
            plt.title(f"{chart_type.upper()} Chart", fontsize=14)
            plt.xlabel(cols[0])

            if len(cols) > 1:
                plt.ylabel(cols[1])

            plt.tight_layout()

            # 💾 Save chart
            file_name = f"{chart_type}_{i}.png"
            file_path = os.path.join(save_path, file_name)

            plt.savefig(file_path)
            plt.close()

            saved_charts.append(file_path)

            print(f"Saved: {file_path}")

        except Exception as e:
            print(f"Error generating {chart_type}: {e}")

    return saved_charts


# 🔥 Optional: Direct Run (for testing only)
if __name__ == "__main__":
    import pandas as pd

    # Dummy data for testing
    data = {
        "age": [22, 25, 30, 35, 40, 22, 25],
        "salary": [20000, 25000, 30000, 35000, 40000, 22000, 26000],
        "department": ["A", "B", "A", "B", "C", "A", "C"]
    }

    df = pd.DataFrame(data)

    recommendations = [
        {"type": "histogram", "columns": ["age"]},
        {"type": "scatter", "columns": ["age", "salary"]},
        {"type": "bar", "columns": ["department", "salary"]},
        {"type": "line", "columns": ["age", "salary"]}
    ]

    generate_visualizations(df, recommendations)
