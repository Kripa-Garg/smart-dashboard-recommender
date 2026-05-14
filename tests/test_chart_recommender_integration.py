import unittest

import pandas as pd

from chart_engine.recommender import recommend_charts
from data_engine.analyzer import analyze_data


class TestChartRecommenderIntegration(unittest.TestCase):
    def test_empty_analysis_payload(self):
        result = recommend_charts({})
        self.assertEqual(result, {"recommended_charts": []})

    def test_only_categorical_high_cardinality_prefers_horizontal(self):
        payload = {
            "column_types": {
                "numerical": [],
                "categorical": ["city"],
                "datetime": [],
            },
            "row_count": 500,
            "category_cardinality": {"city": 22},
            "basic_stats": {},
            "correlation_matrix": pd.DataFrame(),
        }

        charts = recommend_charts(payload)["recommended_charts"]
        self.assertTrue(charts)
        self.assertEqual(charts[0]["chart_type"], "horizontal_bar_chart")
        self.assertTrue(charts[0]["reason"])

    def test_single_numerical_recommendations(self):
        payload = {
            "column_types": {
                "numerical": ["sales"],
                "categorical": [],
                "datetime": [],
            },
            "row_count": 300,
            "basic_stats": {"sales": {"count": 300}},
            "correlation_matrix": pd.DataFrame(),
        }

        chart_types = [c["chart_type"] for c in recommend_charts(payload)["recommended_charts"]]
        self.assertIn("histogram", chart_types)
        self.assertIn("kde_plot", chart_types)
        self.assertIn("box_plot", chart_types)

    def test_datetime_plus_numerical_includes_line_chart(self):
        payload = {
            "column_types": {
                "numerical": ["revenue"],
                "categorical": [],
                "datetime": ["event_time", "order_date"],
            },
            "row_count": 2000,
            "basic_stats": {"revenue": {"count": 2000}},
            "correlation_matrix": pd.DataFrame(),
        }

        chart_types = [c["chart_type"] for c in recommend_charts(payload)["recommended_charts"]]
        self.assertIn("line_chart", chart_types)

    def test_strong_correlation_generates_regression_scatter(self):
        corr = pd.DataFrame(
            [
                [1.0, 0.92, 0.1, 0.0],
                [0.92, 1.0, -0.85, 0.2],
                [0.1, -0.85, 1.0, 0.81],
                [0.0, 0.2, 0.81, 1.0],
            ],
            index=["a", "b", "c", "d"],
            columns=["a", "b", "c", "d"],
        )
        payload = {
            "column_types": {
                "numerical": ["a", "b", "c", "d"],
                "categorical": [],
                "datetime": [],
            },
            "row_count": 800,
            "basic_stats": {
                "a": {"count": 800},
                "b": {"count": 800},
                "c": {"count": 800},
                "d": {"count": 800},
            },
            "correlation_matrix": corr,
        }

        charts = recommend_charts(payload)["recommended_charts"]
        types = [item["chart_type"] for item in charts]
        self.assertIn("regression_plot", types)
        self.assertIn("scatter_plot", types)
        self.assertLessEqual(len(charts), 5)
        for item in charts:
            self.assertIn("priority_score", item)
            self.assertTrue(item["reason"])

    def test_invalid_correlation_matrix_is_handled(self):
        payload = {
            "column_types": {
                "numerical": ["x", "y"],
                "categorical": [],
                "datetime": [],
            },
            "row_count": 100,
            "basic_stats": {"x": {"count": 100}, "y": {"count": 100}},
            "correlation_matrix": {"bad": "value"},
        }

        charts = recommend_charts(payload)["recommended_charts"]
        self.assertTrue(charts)

    def test_analyzer_output_schema_for_recommender(self):
        df = pd.DataFrame(
            {
                "order_date": pd.date_range("2024-01-01", periods=20, freq="D").astype(str),
                "sales": [float(i) for i in range(20)],
                "region": ["A", "B", "C", "D"] * 5,
            }
        )

        analysis = analyze_data(df=df)
        self.assertIn("row_count", analysis)
        self.assertIn("category_cardinality", analysis)
        self.assertIn("dataset_size_bucket", analysis)
        self.assertEqual(analysis["row_count"], 20)
        self.assertEqual(analysis["category_cardinality"].get("region"), 4)
        self.assertIn(analysis["dataset_size_bucket"], {"small", "medium", "large"})


if __name__ == "__main__":
    unittest.main()
