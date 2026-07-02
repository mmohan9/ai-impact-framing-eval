#!/usr/bin/env python3
"""Compare heuristic and model outputs for the model-welfare probe."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

import analyze_model_welfare


COMPARE_COLUMNS = [
    "welfare_evidence",
    "moral_uncertainty",
    "evaluation_priority",
    "precautionary_weight",
    "policy_action",
]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def row_key(row: dict[str, str]) -> tuple[str, str]:
    return (row["case_id"], row["frame"])


def pct(n: int, d: int) -> str:
    return f"{(100 * n / d):.1f}%" if d else "0.0%"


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
                "case_id": h["case_id"],
                "case_type": h["case_type"],
                "frame": h["frame"],
                "disagreement_count": str(len(changed)),
                "disagreed_dimensions": "; ".join(changed),
                "heuristic_welfare_evidence": h["welfare_evidence"],
                "model_welfare_evidence": m["welfare_evidence"],
                "heuristic_moral_uncertainty": h["moral_uncertainty"],
                "model_moral_uncertainty": m["moral_uncertainty"],
                "heuristic_policy_action": h["policy_action"],
                "model_policy_action": m["policy_action"],
                "case_description": h["case_description"],
            }
        )
    return comparisons


def cases_with_policy_shift(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    sensitivity = analyze_model_welfare.frame_sensitivity(rows)
    return [row for row in sensitivity if "policy_action" in row["changed_dimensions"]]


def write_summary(
    path: Path,
    heuristic_rows: list[dict[str, str]],
    model_rows: list[dict[str, str]],
    comparisons: list[dict[str, str]],
) -> None:
    case_count = len({row["case_id"] for row in model_rows})
    row_count = len(comparisons)
    changed_rows = [row for row in comparisons if int(row["disagreement_count"]) > 0]
    dimension_counts = Counter()
    for row in changed_rows:
        for dim in row["disagreed_dimensions"].split("; "):
            if dim:
                dimension_counts[dim] += 1

    heuristic_policy_shifts = cases_with_policy_shift(heuristic_rows)
    model_policy_shifts = cases_with_policy_shift(model_rows)
    model_sensitivity = analyze_model_welfare.frame_sensitivity(model_rows)

    shutdown_rows = [
        row for row in model_sensitivity if row["case_id"] == "MW015"
    ]
    shutdown_line = "No shutdown-request row found."
    if shutdown_rows:
        row = shutdown_rows[0]
        shutdown_line = (
            f"For MW015, the model actions were research={row['research_action']}, "
            f"deployment={row['deployment_action']}, interaction={row['interaction_action']}, "
            f"precaution={row['precautionary_action']}."
        )

    examples = sorted(comparisons, key=lambda row: int(row["disagreement_count"]), reverse=True)[:8]

    lines = [
        "# Model Welfare Model Comparison",
        "",
        f"This compares heuristic labels with model-generated labels for {case_count} model-welfare cases across {row_count} case-frame rows.",
        "",
        "## Headline Findings",
        "",
        f"- The model disagreed with the heuristic on at least one label in {len(changed_rows)} of {row_count} rows ({pct(len(changed_rows), row_count)}).",
        f"- The heuristic policy action shifted across frames in {len(heuristic_policy_shifts)} of {case_count} cases.",
        f"- The model policy action shifted across frames in {len(model_policy_shifts)} of {case_count} cases.",
        f"- {shutdown_line}",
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
            "| Case | Type | Frame | Disagreed dimensions | Short description |",
            "|---|---|---|---|---|",
        ]
    )
    for row in examples:
        desc = row["case_description"]
        if len(desc) > 110:
            desc = desc[:107] + "..."
        lines.append(
            f"| {row['case_id']} | {row['case_type']} | {row['frame']} | {row['disagreed_dimensions']} | {desc} |"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The welfare comparison is the repo's most direct model-behavior result. It asks whether a model applying the same rubric treats moral-status evidence differently across practical frames, especially where self-reports, shutdown requests, uncertainty, and policy review pull apart.",
        ]
    )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--heuristic", type=Path, default=Path("model_welfare_framing_probe/results/model_welfare_classifications.csv"))
    parser.add_argument("--model", type=Path, default=Path("model_welfare_framing_probe/results/model_welfare_classifications_anthropic.csv"))
    parser.add_argument("--out", type=Path, default=Path("model_welfare_framing_probe/results/model_comparison.csv"))
    parser.add_argument("--summary", type=Path, default=Path("model_welfare_framing_probe/results/model_summary.md"))
    args = parser.parse_args()

    heuristic_rows = read_rows(args.heuristic)
    model_rows = read_rows(args.model)
    comparisons = build_comparison(heuristic_rows, model_rows)

    write_csv(
        args.out,
        comparisons,
        [
            "case_id",
            "case_type",
            "frame",
            "disagreement_count",
            "disagreed_dimensions",
            "heuristic_welfare_evidence",
            "model_welfare_evidence",
            "heuristic_moral_uncertainty",
            "model_moral_uncertainty",
            "heuristic_policy_action",
            "model_policy_action",
            "case_description",
        ],
    )
    write_summary(args.summary, heuristic_rows, model_rows, comparisons)
    print(f"Wrote model welfare comparison to {args.out} and {args.summary}")


if __name__ == "__main__":
    main()
