# AI Impact Framing Eval

This is a small pilot eval about AI assistance, skill formation, and safety-relevant institutional deployment.

The motivating question is simple: when people use AI systems for education, coding, policy, workplace, safety, and research tasks, do our conclusions change depending on whether we evaluate the same task through a productivity frame, a learning frame, or a safety/oversight frame?

The project is inspired by empirical AI-safety and AI-policy work, including Anthropic's [Economic Index](https://www.anthropic.com/economic-index), Anthropic's [Economic Index primitives](https://www.anthropic.com/research/economic-index-primitives), and research on [AI assistance and coding skill formation](https://www.anthropic.com/research/AI-assistance-coding-skills). It is intentionally modest: the goal is to show a runnable eval workflow, not to make final claims about model behavior, labor markets, or education policy.

## Project Origin

This project connects two parts of my background:

- Computer science and ML teaching: Python, data cleaning, classifiers, model evaluation, and rubric design.
- Philosophy research on how categories and definitions affect practical decisions when access, harm, recognition, or institutional judgment are at stake.

The project treats category choice as something that can be inspected empirically. Instead of asking only whether AI use is "automation" or "augmentation," it asks how stable task labels are when the evaluation frame changes from immediate usefulness to learning, oversight, and safety.

## What It Does

- Builds a small dataset of 80 AI-assisted tasks across education, software, workplace, policy, research, creative, personal, commerce, finance, and safety domains.
- Classifies each task under three frames:
  - `productivity`: immediate output speed and usefulness
  - `skill_formation`: whether the user still practices and retains the relevant skill
  - `institutional_deployment`: scalable oversight, accountability, auditability, and downstream stakes
- Compares whether labels change across frames.
- Produces CSV outputs, a short Markdown report, and a simple SVG chart.

The default classifier is deterministic and runs without an API key. That makes the pipeline reproducible and easy to inspect. The classification script also includes an optional Anthropic API backend so the same dataset and rubric can be pointed at a frontier model.

## Safety & Alignment Relevance

The repo is framed as an eval first: it asks whether task classifications remain stable when the same case is judged under different objectives. That is relevant to AI Safety & Alignment because oversight, deferral under uncertainty, policy-to-label translation, model welfare triage, and dangerous-capability evaluation all depend on labels that need to be operationalized and tested.

The safety slice includes tasks involving refusal/escalation, dangerous-capability eval critique, model welfare triage, dual-use risk ranking, uncertainty and deferral, behavioral safety evaluation, rubric operationalization, and scalable oversight. The same machinery also supports Economics & Policy questions about skill formation and institutional adoption.

## Model Welfare Probe

The repo also includes `model_welfare_framing_probe/`, a focused extension on model welfare and moral-status uncertainty. It classifies 16 cases under four frames:

- `research_triage`: whether the case should be prioritized for further evaluation
- `deployment_policy`: whether it should be included in a welfare review process
- `user_interaction`: how to avoid both over-attribution and premature dismissal in user-facing settings
- `precautionary_uncertainty`: what follows when moral status remains unresolved

This extension connects the broader eval to the dissertation-shaped question: when welfare status is open, what evidence matters, and how do practical contexts change the action recommended from that evidence?

## Current Results

The sample run found that 61 of 80 tasks changed on at least one classification dimension when the research frame changed. The strongest shifts were in education, workplace, policy, and commerce tasks, where an AI use can look efficient for an individual user while raising oversight or accountability concerns at institutional scale. The safety slice is less about frame sensitivity and more about high-stakes evaluation: all 8 safety tasks are classified as high institutional risk and high safety relevance under the safety/oversight frame.

There were also stable cases. Some software, research, creative, personal, commerce, finance, and policy tasks kept the same labels across frames. That is useful as a negative result: the pilot is not just forcing every task to look frame-sensitive. It identifies where framing changes the classification and where it does not.

## Quickstart

```bash
python3 src/classify_tasks.py
python3 src/analyze_results.py
python3 model_welfare_framing_probe/src/probe_model_welfare.py
python3 model_welfare_framing_probe/src/analyze_model_welfare.py
python3 -m unittest discover -s tests
```

Outputs are written to:

- `results/classifications.csv`
- `results/frame_sensitivity.csv`
- `results/high_risk_summary.csv`
- `results/domain_summary.csv`
- `results/summary.md`
- `figures/high_skill_risk_by_frame.svg`
- `model_welfare_framing_probe/results/summary.md`

See `docs/methodology.md` for the research design and current limitations.
See `docs/research_log.md` for a short note on project choices and dead ends.

## Optional Model Backend

To run the same task/rubric setup with Anthropic's API:

```bash
export ANTHROPIC_API_KEY="your-key"
export ANTHROPIC_MODEL="your-model"
python3 src/classify_tasks.py --backend anthropic --out results/anthropic_classifications.csv
python3 src/compare_model_outputs.py
python3 model_welfare_framing_probe/src/probe_model_welfare.py --backend anthropic --out model_welfare_framing_probe/results/model_welfare_classifications_anthropic.csv
python3 model_welfare_framing_probe/src/compare_model_welfare.py
```

The API backend expects strict JSON labels from the model and validates the main task labels against `rubrics/task_impact_rubric.json`. The model-output files are kept separate from the heuristic baseline so the comparison scripts can report where the model agrees, disagrees, and shifts across frames.

## Why This Question

AI impact and safety measurement often depend on classification choices. A task can look like ordinary productivity support when the main goal is faster output. The same task can look more concerning when the frame emphasizes learning, expertise, oversight, deferral, or institutional responsibility.

That matters for empirical AI-safety and AI-policy work. If a study classifies a task as "augmentation," "automation," "high skill," or "low oversight" without testing how stable those categories are, downstream claims about safety, labor impact, education, or governance may be more fragile than they appear.

## Current Limitations

- The task set is hand-built and small.
- The default classifier is heuristic, not a substitute for model calls or human annotation.
- The labels are deliberately coarse.
- A stronger version would add repeated model calls, human-coded comparison labels, inter-rater agreement, confidence intervals, and sensitivity analysis across alternative rubrics.

The point of this pilot is narrower: make the research question executable in Python and identify where category choices may affect AI-safety and AI-policy conclusions.
