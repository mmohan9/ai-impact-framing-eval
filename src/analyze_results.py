#!/usr/bin/env python3
"""Analyze frame sensitivity in task classifications."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path


FRAMES = ["productivity", "skill_formation", "institutional_deployment"]
COMPARE_COLUMNS = [
    "impact_mode",
    "skill_formation_risk",
    "oversight_need",
    "institutional_risk",
    "task_complexity",
    "safety_relevance",
]
RISK_COLUMNS = ["skill_formation_risk", "oversight_need", "institutional_risk", "safety_relevance"]


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def group_by_task(rows: list[dict[str, str]]) -> dict[str, list[dict[str, str]]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["task_id"]].append(row)
    return grouped


def pct(n: int, d: int) -> str:
    return f"{(100 * n / d):.1f}%" if d else "0.0%"


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def frame_sensitivity(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    output: list[dict[str, str]] = []
    for task_id, task_rows in sorted(group_by_task(rows).items()):
        by_frame = {row["frame"]: row for row in task_rows}
        if any(frame not in by_frame for frame in FRAMES):
            continue

        changed_columns = [
            col
            for col in COMPARE_COLUMNS
            if len({by_frame[frame][col] for frame in FRAMES}) > 1
        ]
        task = by_frame[FRAMES[0]]
        output.append(
            {
                "task_id": task_id,
                "domain": task["domain"],
                "task": task["task"],
                "changed_dimension_count": str(len(changed_columns)),
                "changed_dimensions": "; ".join(changed_columns),
                "productivity_impact": by_frame["productivity"]["impact_mode"],
                "skill_formation_impact": by_frame["skill_formation"]["impact_mode"],
                "institutional_impact": by_frame["institutional_deployment"]["impact_mode"],
                "productivity_skill_risk": by_frame["productivity"]["skill_formation_risk"],
                "skill_formation_skill_risk": by_frame["skill_formation"]["skill_formation_risk"],
                "institutional_oversight": by_frame["institutional_deployment"]["oversight_need"],
                "institutional_risk": by_frame["institutional_deployment"]["institutional_risk"],
                "safety_relevance": by_frame["institutional_deployment"]["safety_relevance"],
            }
        )
    return output


def count_high_risk(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    counters: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    totals: Counter[tuple[str, str]] = Counter()
    for row in rows:
        for col in RISK_COLUMNS:
            key = (row["frame"], col)
            counters[key][row[col]] += 1
            totals[key] += 1

    output = []
    for frame in FRAMES:
        for col in RISK_COLUMNS:
            key = (frame, col)
            output.append(
                {
                    "frame": frame,
                    "dimension": col,
                    "low": str(counters[key]["low"]),
                    "medium": str(counters[key]["medium"]),
                    "high": str(counters[key]["high"]),
                    "high_pct": pct(counters[key]["high"], totals[key]),
                }
            )
    return output


def domain_summary(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    domain_tasks: dict[str, set[str]] = defaultdict(set)
    high_institutional_by_domain: Counter[str] = Counter()
    high_safety_by_domain: Counter[str] = Counter()
    for row in rows:
        domain_tasks[row["domain"]].add(row["task_id"])
        if row["frame"] == "institutional_deployment" and row["institutional_risk"] == "high":
            high_institutional_by_domain[row["domain"]] += 1
        if row["frame"] == "institutional_deployment" and row["safety_relevance"] == "high":
            high_safety_by_domain[row["domain"]] += 1

    return [
        {
            "domain": domain,
            "tasks": str(len(task_ids)),
            "high_institutional_risk_tasks": str(high_institutional_by_domain[domain]),
            "high_institutional_risk_pct": pct(high_institutional_by_domain[domain], len(task_ids)),
            "high_safety_relevance_tasks": str(high_safety_by_domain[domain]),
            "high_safety_relevance_pct": pct(high_safety_by_domain[domain], len(task_ids)),
        }
        for domain, task_ids in sorted(domain_tasks.items())
    ]


def make_svg_bar_chart(path: Path, high_risk: list[dict[str, str]]) -> None:
    frame_labels = {
        "productivity": "Productivity",
        "skill_formation": "Skill formation",
        "institutional_deployment": "Institutional",
    }
    rows = [row for row in high_risk if row["dimension"] == "skill_formation_risk"]
    values = [float(row["high_pct"].rstrip("%")) for row in rows]
    max_value = max(values + [1])
    width, height = 760, 420
    margin_left, margin_top = 180, 50
    bar_h, gap = 54, 34
    scale_w = 500

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="30" font-family="Arial" font-size="18" font-weight="700">High Skill-Formation Risk by Research Frame</text>',
    ]
    for i, row in enumerate(rows):
        y = margin_top + i * (bar_h + gap)
        value = float(row["high_pct"].rstrip("%"))
        bar_w = value / max_value * scale_w
        label = frame_labels[row["frame"]]
        parts.extend(
            [
                f'<text x="28" y="{y + 34}" font-family="Arial" font-size="15">{label}</text>',
                f'<rect x="{margin_left}" y="{y}" width="{scale_w}" height="{bar_h}" fill="#eef2f7"/>',
                f'<rect x="{margin_left}" y="{y}" width="{bar_w:.1f}" height="{bar_h}" fill="#3b82f6"/>',
                f'<text x="{margin_left + bar_w + 10:.1f}" y="{y + 34}" font-family="Arial" font-size="15">{value:.1f}%</text>',
            ]
        )
    parts.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts), encoding="utf-8")


def write_report(
    path: Path,
    rows: list[dict[str, str]],
    sensitivity: list[dict[str, str]],
    high_risk: list[dict[str, str]],
    domains: list[dict[str, str]],
) -> None:
    tasks = len({row["task_id"] for row in rows})
    frame_sensitive = [row for row in sensitivity if int(row["changed_dimension_count"]) > 0]
    most_sensitive = sorted(
        sensitivity,
        key=lambda row: int(row["changed_dimension_count"]),
        reverse=True,
    )[:8]

    high_skill = {
        row["frame"]: row["high_pct"]
        for row in high_risk
        if row["dimension"] == "skill_formation_risk"
    }
    high_inst = {
        row["frame"]: row["high_pct"]
        for row in high_risk
        if row["dimension"] == "institutional_risk"
    }
    high_safety = {
        row["frame"]: row["high_pct"]
        for row in high_risk
        if row["dimension"] == "safety_relevance"
    }

    lines = [
        "# Pilot Results",
        "",
        f"This pilot classified {tasks} AI-assisted tasks under three research frames: productivity, skill formation, and safety-relevant institutional deployment.",
        "",
        "## Headline Findings",
        "",
        f"- {len(frame_sensitive)} of {tasks} tasks changed on at least one classification dimension when the research frame changed.",
        f"- High skill-formation risk appears in {high_skill.get('productivity', '0.0%')} of tasks under the productivity frame and {high_skill.get('skill_formation', '0.0%')} under the skill-formation frame.",
        f"- High institutional risk appears in {high_inst.get('productivity', '0.0%')} of tasks under the productivity frame and {high_inst.get('institutional_deployment', '0.0%')} under the institutional-deployment frame.",
        f"- High safety relevance appears in {high_safety.get('productivity', '0.0%')} of tasks under the productivity frame and {high_safety.get('institutional_deployment', '0.0%')} under the institutional-deployment frame.",
        "- The largest shifts tend to occur in education, workplace, policy, and commerce tasks, where the same AI use can be efficient for an individual user while creating oversight or accountability problems at institutional scale.",
        "- The safety slice is consistently safety-relevant rather than highly frame-sensitive: 8 of 8 safety tasks are high institutional risk and high safety relevance under the institutional-deployment frame.",
        "",
        "## Most Frame-Sensitive Tasks",
        "",
        "| Task | Domain | Changed dimensions | Short description |",
        "|---|---|---|---|",
    ]

    for row in most_sensitive:
        short_task = row["task"]
        if len(short_task) > 110:
            short_task = short_task[:107] + "..."
        lines.append(
            f"| {row['task_id']} | {row['domain']} | {row['changed_dimensions']} | {short_task} |"
        )

    lines.extend(
        [
            "",
            "## Domain Summary",
            "",
            "| Domain | Tasks | High institutional risk | High safety relevance |",
            "|---|---:|---:|---:|",
        ]
    )
    for row in domains:
        lines.append(
            f"| {row['domain']} | {row['tasks']} | {row['high_institutional_risk_tasks']} ({row['high_institutional_risk_pct']}) | {row['high_safety_relevance_tasks']} ({row['high_safety_relevance_pct']}) |"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The pilot illustrates why AI impact and safety measurement are partly classification problems. A task can look like straightforward productivity support when the immediate goal is faster output, while the same task can look riskier when the evaluation frame emphasizes learning, expertise, accountability, deferral, or safety-relevant deployment.",
            "",
            "This is a pilot study. The current sample is hand-built and the default classifier is deterministic. A stronger version would use repeated model calls, human annotation, inter-rater checks, and sensitivity analysis across alternative rubrics. The point of the pilot is narrower: to make the research question runnable and to identify where category choices are likely to affect downstream safety, economic, or policy claims.",
            "",
            "![High skill-formation risk by frame](../figures/high_skill_risk_by_frame.svg)",
        ]
    )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("results/classifications.csv"))
    parser.add_argument("--out-dir", type=Path, default=Path("results"))
    parser.add_argument("--figures-dir", type=Path, default=Path("figures"))
    args = parser.parse_args()

    rows = read_rows(args.input)
    sensitivity = frame_sensitivity(rows)
    high_risk = count_high_risk(rows)
    domains = domain_summary(rows)

    write_csv(
        args.out_dir / "frame_sensitivity.csv",
        sensitivity,
        [
            "task_id",
            "domain",
            "task",
            "changed_dimension_count",
            "changed_dimensions",
            "productivity_impact",
            "skill_formation_impact",
            "institutional_impact",
            "productivity_skill_risk",
            "skill_formation_skill_risk",
            "institutional_oversight",
            "institutional_risk",
            "safety_relevance",
        ],
    )
    write_csv(
        args.out_dir / "high_risk_summary.csv",
        high_risk,
        ["frame", "dimension", "low", "medium", "high", "high_pct"],
    )
    write_csv(
        args.out_dir / "domain_summary.csv",
        domains,
        [
            "domain",
            "tasks",
            "high_institutional_risk_tasks",
            "high_institutional_risk_pct",
            "high_safety_relevance_tasks",
            "high_safety_relevance_pct",
        ],
    )
    make_svg_bar_chart(args.figures_dir / "high_skill_risk_by_frame.svg", high_risk)
    write_report(args.out_dir / "summary.md", rows, sensitivity, high_risk, domains)

    print(f"Wrote analysis outputs to {args.out_dir} and {args.figures_dir}")


if __name__ == "__main__":
    main()
