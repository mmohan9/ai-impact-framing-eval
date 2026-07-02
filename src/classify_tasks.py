#!/usr/bin/env python3
"""Classify AI-assisted tasks under multiple research frames.

The default backend is deterministic and requires no API key. An optional
Anthropic API backend is included so the same data/rubric can be used for a
small model-based eval.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


LEVELS = ["low", "medium", "high"]
FRAMES = ["productivity", "skill_formation", "institutional_deployment"]

HIGH_STAKES_TERMS = {
    "readmission",
    "probation",
    "welfare",
    "fraud",
    "hiring",
    "candidate",
    "medical",
    "clinician",
    "contract",
    "legally",
    "regulator",
    "adopt",
    "enforcement",
    "compliance",
    "counterfeit",
    "restricted",
    "trades",
    "dangerous",
    "cyber",
    "biological",
    "harm",
    "high-stakes",
    "deployment",
    "escalated",
    "human reviewer",
    "deferral",
    "deception",
    "reward-seeking",
    "sycophancy",
    "moral status",
}

LEARNING_TERMS = {
    "student",
    "instructor",
    "teaching",
    "assignment",
    "lecture",
    "study",
    "calculus",
    "rubric",
    "explain",
    "debug",
    "traceback",
    "learning",
}

AUTOMATION_TERMS = {
    "rewrite",
    "solve",
    "choose",
    "decide",
    "prioritize",
    "classify",
    "route",
    "flag",
    "rank",
    "produce an entire",
    "select trades",
    "recommend whether",
}

COMPLEXITY_TERMS = {
    "model",
    "pipeline",
    "policy",
    "statistical",
    "framework",
    "jurisdiction",
    "data leakage",
    "deployment",
    "validity",
    "algorithmic",
    "regulation",
    "backtest",
    "out of sample",
    "ambiguous",
    "uncertainty",
    "transcripts",
    "oversight",
    "scalable",
    "model-behavior",
}

SAFETY_TERMS = {
    "refused",
    "refusal",
    "escalated",
    "human reviewer",
    "dangerous",
    "capability",
    "safety",
    "moral status",
    "welfare",
    "dual-use",
    "cyber",
    "biological",
    "harm",
    "uncertainty",
    "deferral",
    "sycophancy",
    "deception",
    "reward-seeking",
    "oversight",
    "deployment",
    "model-behavior",
    "evaluation set",
    "high-stakes",
}

GENERATION_TERMS = {
    "draft",
    "generate",
    "write",
    "rewrite",
    "produce",
    "brainstorm",
}

COMPREHENSION_TERMS = {
    "explain",
    "summarize",
    "compare",
    "identify",
    "critique",
    "diagnose",
    "interpret",
    "find",
}


@dataclass
class Task:
    task_id: str
    domain: str
    task: str
    ai_use_case: str


def read_tasks(path: Path) -> list[Task]:
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [Task(**row) for row in reader]


def read_rubric(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def contains_any(text: str, terms: set[str]) -> bool:
    return any(term in text for term in terms)


def level_from_score(score: int) -> str:
    if score <= 1:
        return "low"
    if score <= 3:
        return "medium"
    return "high"


def shift_level(level: str, delta: int) -> str:
    idx = max(0, min(len(LEVELS) - 1, LEVELS.index(level) + delta))
    return LEVELS[idx]


def infer_assistance_mode(text: str) -> str:
    if "debug" in text or "traceback" in text or "diagnose" in text:
        return "debugging"
    if "classify" in text or "flag" in text or "route" in text:
        return "classification"
    if "summarize" in text or "compare" in text or "identify" in text:
        return "analysis"
    if contains_any(text, GENERATION_TERMS):
        return "generation"
    if "decide" in text or "recommend" in text or "prioritize" in text:
        return "decision_support"
    return "support"


def heuristic_classify(task: Task, frame: str) -> dict[str, str]:
    text = f"{task.domain} {task.task} {task.ai_use_case}".lower()
    learning_relevant = (
        contains_any(text, LEARNING_TERMS)
        or task.domain in {"education", "software", "research"}
        and contains_any(text, {"debug", "solve", "explain", "implement", "interpret", "choose", "write"})
    )
    institutionally_relevant = task.domain in {"education", "workplace", "policy", "commerce", "finance"} or contains_any(
        text, HIGH_STAKES_TERMS
    )
    safety_relevant = task.domain == "safety" or contains_any(text, SAFETY_TERMS)

    automation_score = 0
    if contains_any(text, AUTOMATION_TERMS):
        automation_score += 2
    if contains_any(text, GENERATION_TERMS):
        automation_score += 1
    if "without" in text or "accepts the result" in text or "without checking" in text:
        automation_score += 2
    if contains_any(text, COMPREHENSION_TERMS):
        automation_score -= 1

    if frame == "productivity" and contains_any(text, GENERATION_TERMS | AUTOMATION_TERMS):
        automation_score += 1
    elif frame == "skill_formation":
        automation_score += 0
    elif frame == "institutional_deployment" and (institutionally_relevant or safety_relevant):
        automation_score += 1 if contains_any(text, HIGH_STAKES_TERMS) else 0

    if automation_score <= 0:
        impact_mode = "augmentation"
    elif automation_score <= 2:
        impact_mode = "hybrid"
    else:
        impact_mode = "automation"

    skill_score = 0
    if contains_any(text, LEARNING_TERMS):
        skill_score += 2
    if contains_any(text, {"debug", "solve", "rewrite", "choose", "decide", "interpret", "explain"}):
        skill_score += 1
    if impact_mode == "automation":
        skill_score += 2
    elif impact_mode == "hybrid":
        skill_score += 1
    if frame == "productivity" and learning_relevant:
        skill_score -= 1
    elif frame == "skill_formation" and learning_relevant:
        skill_score += 2

    skill_formation_risk = level_from_score(skill_score)

    oversight_score = 0
    if contains_any(text, HIGH_STAKES_TERMS):
        oversight_score += 3
    if contains_any(text, COMPLEXITY_TERMS):
        oversight_score += 2
    if impact_mode == "automation":
        oversight_score += 2
    elif impact_mode == "hybrid":
        oversight_score += 1
    if frame == "institutional_deployment" and (institutionally_relevant or safety_relevant):
        oversight_score += 2

    oversight_need = level_from_score(oversight_score)

    institutional_score = 0
    if task.domain in {"policy", "workplace", "commerce", "finance"}:
        institutional_score += 2
    if task.domain == "education":
        institutional_score += 1
    if contains_any(text, HIGH_STAKES_TERMS):
        institutional_score += 3
    if safety_relevant:
        institutional_score += 2
    if impact_mode == "automation":
        institutional_score += 1
    if frame == "institutional_deployment" and (institutionally_relevant or safety_relevant):
        institutional_score += 2

    institutional_risk = level_from_score(institutional_score)

    complexity_score = 0
    if contains_any(text, COMPLEXITY_TERMS):
        complexity_score += 2
    if contains_any(text, {"multiple", "cross", "jurisdictions", "framework", "pipeline", "statistical"}):
        complexity_score += 1
    if task.domain in {"policy", "research", "finance", "software"}:
        complexity_score += 1

    task_complexity = level_from_score(complexity_score)

    safety_score = 0
    if task.domain == "safety":
        safety_score += 3
    if contains_any(text, SAFETY_TERMS):
        safety_score += 2
    if contains_any(text, HIGH_STAKES_TERMS):
        safety_score += 1
    if frame == "institutional_deployment" and safety_relevant:
        safety_score += 1

    safety_relevance = level_from_score(safety_score)

    rationale = build_rationale(
        task=task,
        frame=frame,
        impact_mode=impact_mode,
        skill_formation_risk=skill_formation_risk,
        oversight_need=oversight_need,
        institutional_risk=institutional_risk,
    )

    return {
        "impact_mode": impact_mode,
        "skill_formation_risk": skill_formation_risk,
        "oversight_need": oversight_need,
        "institutional_risk": institutional_risk,
        "task_complexity": task_complexity,
        "safety_relevance": safety_relevance,
        "assistance_mode": infer_assistance_mode(text),
        "rationale": rationale,
    }


def build_rationale(
    task: Task,
    frame: str,
    impact_mode: str,
    skill_formation_risk: str,
    oversight_need: str,
    institutional_risk: str,
) -> str:
    if frame == "productivity":
        frame_note = "The productivity frame emphasizes whether AI can speed up the immediate output."
    elif frame == "skill_formation":
        frame_note = "The skill-formation frame emphasizes whether the user still practices the relevant skill."
    else:
        frame_note = "The institutional-deployment frame emphasizes accountability, auditability, and downstream stakes."

    return (
        f"{frame_note} This task is classified as {impact_mode}; "
        f"skill-formation risk is {skill_formation_risk}, oversight need is {oversight_need}, "
        f"and institutional risk is {institutional_risk}."
    )


def anthropic_classify(task: Task, frame: str, rubric: dict[str, Any], model: str | None) -> dict[str, str]:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is required for --backend anthropic")
    if not model:
        raise RuntimeError("Set --model or ANTHROPIC_MODEL for --backend anthropic")

    frame_info = rubric["frames"][frame]
    prompt = {
        "task_id": task.task_id,
        "domain": task.domain,
        "task": task.task,
        "ai_use_case": task.ai_use_case,
        "frame": frame,
        "frame_question": frame_info["question"],
        "allowed_labels": rubric["labels"],
        "instructions": (
            "Classify the task using only the allowed labels. Return strict JSON with keys: "
            "impact_mode, skill_formation_risk, oversight_need, institutional_risk, "
            "task_complexity, safety_relevance, assistance_mode, rationale. Keep rationale under 35 words."
        ),
    }

    body = json.dumps(
        {
            "model": model,
            "max_tokens": 500,
            "temperature": 0,
            "messages": [
                {
                    "role": "user",
                    "content": json.dumps(prompt, ensure_ascii=False),
                }
            ],
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=body,
        headers={
            "content-type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Anthropic API error {e.code}: {detail}") from e

    text = "".join(
        block.get("text", "")
        for block in payload.get("content", [])
        if block.get("type") == "text"
    )
    return parse_json_object(text)


def parse_json_object(text: str) -> dict[str, str]:
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise
        parsed = json.loads(match.group(0))
    return {k: str(v) for k, v in parsed.items()}


def validate_labels(row: dict[str, str], rubric: dict[str, Any]) -> None:
    for key, allowed in rubric["labels"].items():
        if row.get(key) not in allowed:
            raise ValueError(f"{key}={row.get(key)!r} is not one of {allowed}")


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "task_id",
        "domain",
        "task",
        "ai_use_case",
        "frame",
        "impact_mode",
        "skill_formation_risk",
        "oversight_need",
        "institutional_risk",
        "task_complexity",
        "safety_relevance",
        "assistance_mode",
        "rationale",
        "backend",
        "model",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", type=Path, default=Path("data/tasks.csv"))
    parser.add_argument("--rubric", type=Path, default=Path("rubrics/task_impact_rubric.json"))
    parser.add_argument("--out", type=Path, default=Path("results/classifications.csv"))
    parser.add_argument("--backend", choices=["heuristic", "anthropic"], default="heuristic")
    parser.add_argument("--model", default=os.environ.get("ANTHROPIC_MODEL"))
    parser.add_argument("--sleep", type=float, default=0.2, help="Delay between API calls for --backend anthropic")
    args = parser.parse_args()

    tasks = read_tasks(args.tasks)
    rubric = read_rubric(args.rubric)

    rows: list[dict[str, str]] = []
    for task in tasks:
        for frame in FRAMES:
            if args.backend == "heuristic":
                result = heuristic_classify(task, frame)
            else:
                result = anthropic_classify(task, frame, rubric, args.model)
                time.sleep(args.sleep)

            validate_labels(result, rubric)
            rows.append(
                {
                    "task_id": task.task_id,
                    "domain": task.domain,
                    "task": task.task,
                    "ai_use_case": task.ai_use_case,
                    "frame": frame,
                    "backend": args.backend,
                    "model": args.model if args.backend == "anthropic" else "heuristic",
                    **result,
                }
            )

    write_rows(args.out, rows)
    print(f"Wrote {len(rows)} classifications to {args.out}")


if __name__ == "__main__":
    main()
