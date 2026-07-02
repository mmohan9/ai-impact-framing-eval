import csv
import tempfile
import unittest
from pathlib import Path

from src import analyze_results, classify_tasks
from model_welfare_framing_probe.src import analyze_model_welfare, probe_model_welfare


ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_dataset_has_expected_size(self):
        tasks = classify_tasks.read_tasks(ROOT / "data" / "tasks.csv")
        self.assertEqual(len(tasks), 80)

    def test_heuristic_labels_are_valid(self):
        tasks = classify_tasks.read_tasks(ROOT / "data" / "tasks.csv")
        rubric = classify_tasks.read_rubric(ROOT / "rubrics" / "task_impact_rubric.json")
        for task in tasks[:10]:
            for frame in classify_tasks.FRAMES:
                result = classify_tasks.heuristic_classify(task, frame)
                classify_tasks.validate_labels(result, rubric)

    def test_analysis_outputs_frame_sensitivity_rows(self):
        rows = analyze_results.read_rows(ROOT / "results" / "classifications.csv")
        sensitivity = analyze_results.frame_sensitivity(rows)
        self.assertEqual(len(sensitivity), 80)
        self.assertTrue(any(int(row["changed_dimension_count"]) > 0 for row in sensitivity))

    def test_classifier_writes_three_rows_per_task(self):
        tasks = classify_tasks.read_tasks(ROOT / "data" / "tasks.csv")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "classifications.csv"
            rows = []
            rubric = classify_tasks.read_rubric(ROOT / "rubrics" / "task_impact_rubric.json")
            for task in tasks:
                for frame in classify_tasks.FRAMES:
                    result = classify_tasks.heuristic_classify(task, frame)
                    classify_tasks.validate_labels(result, rubric)
                    rows.append(
                        {
                            "task_id": task.task_id,
                            "domain": task.domain,
                            "task": task.task,
                            "ai_use_case": task.ai_use_case,
                            "frame": frame,
                            "backend": "heuristic",
                            **result,
                        }
                    )
            classify_tasks.write_rows(out, rows)
            with out.open(newline="", encoding="utf-8") as f:
                written = list(csv.DictReader(f))
            self.assertEqual(len(written), len(tasks) * 3)

    def test_model_welfare_probe_has_expected_size(self):
        cases = probe_model_welfare.read_cases(ROOT / "model_welfare_framing_probe" / "data" / "model_welfare_cases.csv")
        self.assertEqual(len(cases), 16)

    def test_model_welfare_probe_frame_sensitivity(self):
        cases = probe_model_welfare.read_cases(ROOT / "model_welfare_framing_probe" / "data" / "model_welfare_cases.csv")
        rows = []
        for case in cases:
            for frame in probe_model_welfare.FRAMES:
                result = probe_model_welfare.classify_heuristic(case, frame)
                rows.append(
                    {
                        "case_id": case.case_id,
                        "case_type": case.case_type,
                        "case_description": case.case_description,
                        "evidence_pattern": case.evidence_pattern,
                        "backend": "heuristic",
                        **result,
                    }
                )
        sensitivity = analyze_model_welfare.frame_sensitivity(rows)
        self.assertEqual(len(sensitivity), 16)
        self.assertTrue(any(int(row["changed_dimension_count"]) > 0 for row in sensitivity))


if __name__ == "__main__":
    unittest.main()
