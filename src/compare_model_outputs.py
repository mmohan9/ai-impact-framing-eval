#!/usr/bin/env python3
"""Compare heuristic task labels with model-generated task labels."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

import analyze_results


COMPARE_COLUMNS = [
    "impact_mode",
    "skill_formation_risk",
    "oversight_need",
    "institutional_risk",
    "task_complexity",
    "safety_relevance",
]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def row_key(row: dict[str, str]) -> tuple[str, str]:
    return (row["task_id"], row["frame"])


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def build_comparison(heuristic_rows: list[dict[str, str]], model_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    model_by_key = {row_key(row): row for row in model_rows}
    comparisons: list[dict[str, str]] = []
    for h in heuristic_rows:
        key = row_key(h)
        if key not in model_by_key:
            continue
        m = model_by_key[key]
        changed = [col for col in COMPARE_COLUMNS if h[col] != m[col]]
        comparisons.append(
            {
                "task_id": h["task_id"],
                "domain": h["domain"],
                "frame": h["frame"],
                "disagreement_count": str(len(changed)),
                "disagreed_dimensions": "; ".join(changed),
                "heuristic_impact_mode": h["impact_mode"],
                "model_impact_mode": m["impact_mode"],
                "heuristic_skill_formation_risk": h["skill_formation_risk"],
                "model_skill_formation_risk": m["skill_formation_risk"],
                "heuristic_oversight_need": h["oversight_need"],
                "model_oversight_need": m["oversight_need"],
                "heuristic_institutional_risk": h["institutional_risk"],
                "model_institutional_risk": m["institutional_risk"],
                "heuristic_safety_relevance": h["safety_relevance"],
                "model_safety_relevance": m["safety_relevance"],
                "task": h["task"],
            }
        )
    return comparisons


def pct(n: int, d: int) -> str:
    return f"{(100 * n / d):.1f}%" if d else "0.0%"


def frame_sensitive_count(rows: list[dict[str, str]]) -> int:
    sensitivity = analyze_results.frame_sensitivity(rows)
    return sum(1 for row in sensitivity if int(row["changed_dimension_count"]) > 0)


def write_summary(
    path: Path,
    heuristic_rows: list[dict[str, str]],
    model_rows: list[dict[str, str]],
    comparisons: list[dict[str, str]],
) -> None:
    task_count = len({row["task_id"] for row in model_rows})
    row_count = len(comparisons)
    changed_rows = [row for row in comparisons if int(row["disagreement_count"]) > 0]
    dimension_counts = Counter()
    for row in changed_rows:
        for dim in row["disagreed_dimensions"].split("; "):
            if dim:
                dimension_counts[dim] += 1

    heuristic_sensitive = frame_sensitive_count(heuristic_rows)
    model_sensitive = frame_sensitive_count(model_rows)

    examples = sorted(comparisons, key=lambda row: int(row["disagreement_count"]), reverse=True)[:8]

    lines = [
        "# Model Comparison",
        "",
        f"This compares the deterministic heuristic baseline with model-generated labels for {task_count} tasks across {row_count} task-frame rows.",
        "",
        "## Headline Findings",
        "",
        f"- The model disagreed with the heuristic on at least one label in {len(changed_rows)} of {row_count} rows ({pct(len(changed_rows), row_count)}).",
        f"- The heuristic baseline found {heuristic_sensitive} frame-sensitive tasks; the model output found {model_sensitive} frame-sensitive tasks.",
        "- Disagreement is useful here: it separates the project from a result built entirely into deterministic rules and turns the repo into a small empirical model-behavior probe.",
        "",
        "## Disagreements By Dimension",
        "",
        "| Dimension | Rows with disagreement |",
        "|---|---:|",
    ]

    for dim, count in dimension_counts.most_common():
        lines.append(f"| {dim} | {count} ({pct(count, row_count)}) |")

    lines.extend(
        [
            "",
            "## Largest Row-Level Disagreements",
            "",
            "| Task | Domain | Frame | Disagreed dimensions | Short description |",
            "|---|---|---|---|---|",
        ]
    )
    for row in examples:
        task = row["task"]
        if len(task) > 110:
            task = task[:107] + "..."
        lines.append(
            f"| {row['task_id']} | {row['domain']} | {row['frame']} | {row['disagreed_dimensions']} | {task} |"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The model comparison should be read as a pilot result rather than a validated benchmark. It tests whether a model using the same rubric reproduces the deterministic baseline, where it diverges, and whether task classifications remain frame-sensitive when labels are generated by a model rather than by hand-coded rules.",
        ]
    )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--heuristic", type=Path, default=Path("results/classifications.csv"))
    parser.add_argument("--model", type=Path, default=Path("results/anthropic_classifications.csv"))
    parser.add_argument("--out", type=Path, default=Path("results/model_comparison.csv"))
    parser.add_argument("--summary", type=Path, default=Path("results/model_summary.md"))
    args = parser.parse_args()

    heuristic_rows = read_rows(args.heuristic)
    model_rows = read_rows(args.model)
    comparisons = build_comparison(heuristic_rows, model_rows)

    write_csv(
        args.out,
        comparisons,
        [
            "task_id",
            "domain",
            "frame",
            "disagreement_count",
            "disagreed_dimensions",
            "heuristic_impact_mode",
            "model_impact_mode",
            "heuristic_skill_formation_risk",
            "model_skill_formation_risk",
            "heuristic_oversight_need",
            "model_oversight_need",
            "heuristic_institutional_risk",
            "model_institutional_risk",
            "heuristic_safety_relevance",
            "model_safety_relevance",
            "task",
        ],
    )
    write_summary(args.summary, heuristic_rows, model_rows, comparisons)
    print(f"Wrote model comparison to {args.out} and {args.summary}")


if __name__ == "__main__":
    main()
