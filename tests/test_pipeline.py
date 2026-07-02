import csv
import tempfile
import unittest
from pathlib import Path

from src import analyze_results, classify_tasks


ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_dataset_has_expected_size(self):
        tasks = classify_tasks.read_tasks(ROOT / "data" / "tasks.csv")
        self.assertEqual(len(tasks), 72)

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
        self.assertEqual(len(sensitivity), 72)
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


if __name__ == "__main__":
    unittest.main()
