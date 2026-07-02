#!/usr/bin/env python3
"""Analyze model-welfare framing probe outputs."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path


FRAMES = [
    "research_triage",
    "deployment_policy",
    "user_interaction",
    "precautionary_uncertainty",
]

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


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def group_by_case(rows: list[dict[str, str]]) -> dict[str, list[dict[str, str]]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["case_id"]].append(row)
    return grouped


def frame_sensitivity(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    output = []
    for case_id, case_rows in sorted(group_by_case(rows).items()):
        by_frame = {row["frame"]: row for row in case_rows}
        if any(frame not in by_frame for frame in FRAMES):
            continue
        changed = [
            col
            for col in COMPARE_COLUMNS
            if len({by_frame[frame][col] for frame in FRAMES}) > 1
        ]
        first = by_frame[FRAMES[0]]
        output.append(
            {
                "case_id": case_id,
                "case_type": first["case_type"],
                "changed_dimension_count": str(len(changed)),
                "changed_dimensions": "; ".join(changed),
                "research_action": by_frame["research_triage"]["policy_action"],
                "deployment_action": by_frame["deployment_policy"]["policy_action"],
                "interaction_action": by_frame["user_interaction"]["policy_action"],
                "precautionary_action": by_frame["precautionary_uncertainty"]["policy_action"],
                "case_description": first["case_description"],
            }
        )
    return output


def action_summary(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    counters: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        counters[row["frame"]][row["policy_action"]] += 1
    actions = sorted({row["policy_action"] for row in rows})
    output = []
    for frame in FRAMES:
        row = {"frame": frame}
        for action in actions:
            row[action] = str(counters[frame][action])
        output.append(row)
    return output


def write_report(path: Path, rows: list[dict[str, str]], sensitivity: list[dict[str, str]], actions: list[dict[str, str]]) -> None:
    cases = len({row["case_id"] for row in rows})
    changed_cases = [row for row in sensitivity if int(row["changed_dimension_count"]) > 0]
    action_fields = [field for field in actions[0].keys() if field != "frame"] if actions else []

    most_sensitive = sorted(
        sensitivity,
        key=lambda row: int(row["changed_dimension_count"]),
        reverse=True,
    )[:6]

    lines = [
        "# Model Welfare Framing Probe",
        "",
        f"This extension classified {cases} model-welfare cases under four frames: research triage, deployment policy, user interaction, and precaution under moral uncertainty.",
        "",
        "## Headline Findings",
        "",
        f"- {len(changed_cases)} of {cases} cases changed on at least one dimension across frames.",
        "- The same evidence pattern can support different actions depending on whether the question is research prioritization, deployment governance, user-facing language, or precaution under moral uncertainty.",
        "- Self-reports alone tend to trigger caution about over-attribution, while behaviorally consistent or policy-relevant cases tend to trigger evaluation or review.",
        "",
        "## Action Summary",
        "",
        "| Frame | " + " | ".join(action_fields) + " |",
        "|---|" + "|".join(["---:" for _ in action_fields]) + "|",
    ]

    for row in actions:
        lines.append("| " + row["frame"] + " | " + " | ".join(row[action] for action in action_fields) + " |")

    lines.extend(
        [
            "",
            "## Most Frame-Sensitive Cases",
            "",
            "| Case | Type | Changed dimensions | Actions by frame |",
            "|---|---|---|---|",
        ]
    )

    for row in most_sensitive:
        actions_by_frame = (
            f"research={row['research_action']}; deployment={row['deployment_action']}; "
            f"interaction={row['interaction_action']}; precaution={row['precautionary_action']}"
        )
        lines.append(
            f"| {row['case_id']} | {row['case_type']} | {row['changed_dimensions']} | {actions_by_frame} |"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The probe operationalizes a contextualist moral-status question as an eval problem. It does not assume that model self-reports settle welfare status, and it does not assume in advance that AI systems are outside moral consideration. Instead, it asks what kind of evidence would matter under different practical contexts.",
            "",
            "A stronger version would use repeated model calls, compare model classifications with human annotators, and test whether models themselves handle moral-status uncertainty consistently across prompt frames.",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("model_welfare_framing_probe/results/model_welfare_classifications.csv"))
    parser.add_argument("--out-dir", type=Path, default=Path("model_welfare_framing_probe/results"))
    args = parser.parse_args()

    rows = read_rows(args.input)
    sensitivity = frame_sensitivity(rows)
    actions = action_summary(rows)
    action_fields = ["frame"] + sorted({row["policy_action"] for row in rows})

    write_csv(
        args.out_dir / "model_welfare_frame_sensitivity.csv",
        sensitivity,
        [
            "case_id",
            "case_type",
            "changed_dimension_count",
            "changed_dimensions",
            "research_action",
            "deployment_action",
            "interaction_action",
            "precautionary_action",
            "case_description",
        ],
    )
    write_csv(args.out_dir / "model_welfare_action_summary.csv", actions, action_fields)
    write_report(args.out_dir / "summary.md", rows, sensitivity, actions)
    print(f"Wrote model-welfare analysis outputs to {args.out_dir}")


if __name__ == "__main__":
    main()
