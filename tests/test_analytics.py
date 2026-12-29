import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
from types import SimpleNamespace

import pandas as pd

from analytics.data import load_data, describe_schema
from analytics.engine import execute
from analytics.plans import parse_plan, validate_plan
from analytics.provider import make_plan
from analytics.charts import chart_data, write_chart

ROOT = Path(__file__).resolve().parents[1]


def plan(*actions):
    return parse_plan(json.dumps({"status":"ok", "analyses": list(actions)}))


class DataTests(unittest.TestCase):
    def test_synthetic_sample(self):
        frame = load_data(ROOT / "examples/synthetic_deliveries.csv")
        self.assertEqual(len(frame), 24)
        self.assertIn("time_taken_in_mins", frame)
        self.assertEqual(describe_schema(frame)["distance"], "number")

    def test_private_fields_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "data.csv"
            p.write_text("city_name,time_taken_in_mins,driver_id,Delivery_full_address\n"
                         "Demo,12,SECRET_ID,PRIVATE_ADDRESS\n", encoding="utf-8")
            frame = load_data(p)
            self.assertEqual(list(frame.columns), ["city_name", "time_taken_in_mins"])
            self.assertNotIn("PRIVATE_ADDRESS", frame.to_string())

    def test_non_csv_rejected(self):
        with self.assertRaises(ValueError):
            load_data(ROOT / "README.md")

    def test_empty_data_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "empty.csv"
            p.write_text("city_name\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_data(p)


class ValidationTests(unittest.TestCase):
    def test_generated_code_rejected(self):
        for raw in ["import os", '{"status":"ok","analyses":[],"python":"print(1)"}',
                    '{"status":"ok","status":"unsupported","analyses":[]}']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_plan(raw)

    def test_unknown_and_private_columns_rejected(self):
        for col in ["Delivery_full_address", "driver_id", "revenue"]:
            with self.subTest(col=col), self.assertRaises(ValueError):
                plan({"metric":"mean","column":col})

    def test_unknown_available_column_rejected(self):
        with self.assertRaises(ValueError):
            validate_plan(plan({"metric":"mean","column":"distance"}), ["city_name"])

    def test_invalid_filter_type_rejected(self):
        with self.assertRaises(ValueError):
            validate_plan(plan({"metric":"count","filters":[{"column":"distance","op":"gt","value":"large"}]}), ["distance"])

    def test_category_range_rejected(self):
        with self.assertRaises(ValueError):
            validate_plan(plan({"metric":"count","filters":[{"column":"city_name","op":"gt","value":"A"}]}), ["city_name"])

    def test_unbounded_limit_and_chart_rejected(self):
        for kwargs in [{"limit":500}, {"chart":"bar"}, {"metric":"sum","column":"city_name"}]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                plan({"metric":"count", **kwargs})

    def test_multiple_analyses_bounded(self):
        with self.assertRaises(ValueError):
            plan(*[{"metric":"count"}]*4)

    def test_unsupported_must_have_no_actions(self):
        with self.assertRaises(ValueError):
            parse_plan('{"status":"unsupported","reason":"No","analyses":[{"metric":"count"}]}')


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame = load_data(ROOT / "examples/synthetic_deliveries.csv")

    def test_group_average(self):
        result = execute(self.frame, plan({"metric":"mean","column":"time_taken_in_mins","group_by":"city_name","chart":"bar"}))
        self.assertEqual([(r["group"],r["value"]) for r in result["results"][0]["rows"]],
                         [("Chennai",37.0),("Coimbatore",27.0),("Madurai",23.0)])

    def test_case_insensitive_filter_and_count(self):
        result = execute(self.frame, plan({"metric":"count","filters":[
            {"column":"city_name","op":"eq","value":"coimbatore"}]}))
        self.assertEqual(result["results"][0]["rows"][0]["value"],8)

    def test_empty_numeric_match_is_null(self):
        result = execute(self.frame, plan({"metric":"mean","column":"distance",
                          "filters":[{"column":"city_name","op":"eq","value":"Unknown"}]}))
        self.assertIsNone(result["results"][0]["rows"][0]["value"])

    def test_missing_numeric_and_group_reported(self):
        frame = pd.DataFrame({"city_name":pd.Series(["X","X",None], dtype="string"),
                              "distance":pd.Series([2,None,3],dtype="Float64")})
        result = execute(frame, plan({"metric":"mean","column":"distance","group_by":"city_name"}))["results"][0]
        self.assertEqual(result["missing_group_rows"],1)
        self.assertEqual(result["rows"][0]["valid_values"],1)
        self.assertEqual(result["rows"][0]["value"],2)

    def test_all_missing_sum_is_null(self):
        frame = pd.DataFrame({"distance":pd.Series([None,None],dtype="Float64")})
        result = execute(frame, plan({"metric":"sum","column":"distance"}))
        self.assertIsNone(result["results"][0]["rows"][0]["value"])

    def test_result_limit(self):
        result = execute(self.frame, plan({"metric":"count","group_by":"city_name","limit":1}))["results"][0]
        self.assertEqual(result["total_groups"],3)
        self.assertEqual(result["returned_rows"],1)

    def test_unsupported_has_no_results(self):
        result = execute(self.frame, parse_plan('{"status":"unsupported","reason":"No revenue field","analyses":[]}'))
        self.assertEqual(result["results"],[])

    def test_execution_does_not_mutate_data(self):
        before = self.frame.copy(deep=True)
        execute(self.frame, plan({"metric":"mean","column":"distance","filters":[{"column":"distance","op":"gte","value":5}]}))
        pd.testing.assert_frame_equal(before,self.frame)

    def test_chart_uses_aggregate_rows(self):
        result = execute(self.frame, plan({"metric":"mean","column":"time_taken_in_mins","group_by":"city_name","chart":"bar"}))
        data = chart_data(result["results"][0])
        self.assertEqual(data["y"],[37.0,27.0,23.0])

    @unittest.skipUnless(importlib.util.find_spec("plotly"), "Plotly not installed")
    def test_real_chart_html(self):
        result = execute(self.frame, plan({"metric":"count","group_by":"city_name","chart":"bar"}))
        with tempfile.TemporaryDirectory() as tmp:
            p = write_chart(result["results"][0], Path(tmp) / "chart.html")
            self.assertIn("plotly", p.read_text(encoding="utf-8").lower())
            self.assertIn("Coimbatore", p.read_text(encoding="utf-8"))


class PlannerTests(unittest.TestCase):
    def test_mock_plan_only_sends_schema_and_question(self):
        client = Mock()
        client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content='{"status":"ok","analyses":[{"metric":"count"}]}'))])
        frame = pd.DataFrame({"city_name":pd.Series(["PRIVATE_CATEGORY"],dtype="string")})
        result = make_plan(client,"test","How many deliveries?",frame)
        self.assertEqual(result.analyses[0].metric,"count")
        payload = client.chat.completions.create.call_args.kwargs["messages"][1]["content"]
        self.assertNotIn("PRIVATE_CATEGORY",payload)
        self.assertIn("city_name",payload)

    def test_invalid_model_plan_fails_before_execution(self):
        client = Mock()
        client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content='{"status":"ok","analyses":[{"metric":"mean","column":"revenue"}]}'))])
        with self.assertRaises(ValueError):
            make_plan(client,"test","Revenue?",pd.DataFrame({"city_name":["A"]}))


if __name__ == "__main__":
    unittest.main()
