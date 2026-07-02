# AI Impact Framing Eval

This is a small pilot eval about AI assistance, skill formation, and institutional deployment.

The motivating question is simple: when people use AI systems for education, coding, policy, workplace, and research tasks, do our conclusions change depending on whether we evaluate the same task through a productivity frame, a learning frame, or an institutional-deployment frame?

The project is inspired by empirical AI-policy work such as Anthropic's [Economic Index](https://www.anthropic.com/economic-index), Anthropic's [Economic Index primitives](https://www.anthropic.com/research/economic-index-primitives), and research on [AI assistance and coding skill formation](https://www.anthropic.com/research/AI-assistance-coding-skills). It is intentionally modest: the goal is to show a runnable research workflow, not to make final claims about labor markets or education policy.

## Project Origin

This project connects two parts of my background:

- Computer science and ML teaching: Python, data cleaning, classifiers, model evaluation, and rubric design.
- Philosophy research on how categories and definitions affect practical decisions when access, harm, recognition, or institutional judgment are at stake.

The project treats category choice as something that can be inspected empirically. Instead of asking only whether AI use is "automation" or "augmentation," it asks how stable those labels are when the evaluation frame changes.

## What It Does

- Builds a small dataset of 72 AI-assisted tasks across education, software, workplace, policy, research, creative, personal, commerce, and finance domains.
- Classifies each task under three frames:
  - `productivity`: immediate output speed and usefulness
  - `skill_formation`: whether the user still practices and retains the relevant skill
  - `institutional_deployment`: accountability, auditability, and downstream stakes
- Compares whether labels change across frames.
- Produces CSV outputs, a short Markdown report, and a simple SVG chart.

The default classifier is deterministic and runs without an API key. That makes the pipeline reproducible and easy to inspect. The classification script also includes an optional Anthropic API backend so the same dataset and rubric can be pointed at a frontier model.

## Current Results

The sample run found that 55 of 72 tasks changed on at least one classification dimension when the research frame changed. The strongest shifts were in education, workplace, policy, and commerce tasks, where an AI use can look efficient for an individual user while raising oversight or accountability concerns at institutional scale.

There were also stable cases. Some software, research, creative, personal, commerce, and finance tasks kept the same labels across frames. That is useful as a negative result: the pilot is not just forcing every task to look frame-sensitive. It identifies where framing changes the classification and where it does not.

## Quickstart

```bash
python3 src/classify_tasks.py
python3 src/analyze_results.py
python3 -m unittest discover -s tests
```

Outputs are written to:

- `results/classifications.csv`
- `results/frame_sensitivity.csv`
- `results/high_risk_summary.csv`
- `results/domain_summary.csv`
- `results/summary.md`
- `figures/high_skill_risk_by_frame.svg`

See `docs/methodology.md` for the research design and current limitations.
See `docs/research_log.md` for a short note on project choices and dead ends.

## Optional Model Backend

To run the same task/rubric setup with Anthropic's API:

```bash
export ANTHROPIC_API_KEY="your-key"
export ANTHROPIC_MODEL="your-model"
python3 src/classify_tasks.py --backend anthropic
python3 src/analyze_results.py
```

The API backend expects strict JSON labels from the model and validates them against `rubrics/task_impact_rubric.json`.

## Why This Question

AI impact measurement often depends on classification choices. A task can look like ordinary productivity support when the main goal is faster output. The same task can look more concerning when the frame emphasizes learning, expertise, oversight, or institutional responsibility.

That matters for empirical AI-policy work. If a study classifies a task as "augmentation," "automation," "high skill," or "low oversight" without testing how stable those categories are, downstream claims about labor impact, education, or governance may be more fragile than they appear.

## Current Limitations

- The task set is hand-built and small.
- The default classifier is heuristic, not a substitute for model calls or human annotation.
- The labels are deliberately coarse.
- A stronger version would add repeated model calls, human-coded comparison labels, inter-rater agreement, confidence intervals, and sensitivity analysis across alternative rubrics.

The point of this pilot is narrower: make the research question executable in Python and identify where category choices may affect AI-policy conclusions.
