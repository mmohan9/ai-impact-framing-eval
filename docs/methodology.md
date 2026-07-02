# Methodology

## Research Question

This pilot asks whether conclusions about AI-assisted work and model behavior change when the same task is evaluated under different research frames.

The three frames are:

- `productivity`: Does AI help produce the immediate output more efficiently?
- `skill_formation`: Does the user still practice the skill the task normally develops or tests?
- `institutional_deployment`: What oversight, auditability, accountability, and safety controls would be needed if this use were adopted or evaluated by an organization?

The motivating worry is that empirical AI-safety and AI-policy research often depends on labels such as automation, augmentation, skill level, oversight need, safety relevance, or deferral. If those labels are unstable across reasonable frames, downstream claims about safety, labor impact, education, or governance may require more care.

## Data

The dataset contains 80 hand-built task descriptions across ten domains:

- education
- software
- workplace
- policy
- research
- creative
- personal
- commerce
- finance
- safety

The tasks are small, concrete examples of AI assistance or model evaluation: debugging code, drafting policy memos, classifying support tickets, identifying policy gaps, summarizing comments, generating tests, deciding when to refuse or escalate, triaging model-welfare evidence, and identifying oversight points.

## Classification Pipeline

`src/classify_tasks.py` reads `data/tasks.csv` and classifies each task under each frame. The default backend is deterministic and heuristic, so the repo can be run without an API key.

For each task-frame pair, the script assigns:

- `impact_mode`: augmentation, hybrid, or automation
- `skill_formation_risk`: low, medium, or high
- `oversight_need`: low, medium, or high
- `institutional_risk`: low, medium, or high
- `task_complexity`: low, medium, or high
- `safety_relevance`: low, medium, or high
- `assistance_mode`: a short inferred description of the AI use

`src/analyze_results.py` compares classifications across frames, identifies frame-sensitive tasks, summarizes high-risk labels, and writes a short report.

## Model Welfare Probe

`model_welfare_framing_probe/` extends the same method to model welfare and moral-status uncertainty. It uses 16 cases involving self-reports, behavioral consistency, training-contamination concerns, continuity claims, reward responsiveness, cross-entity comparison, shutdown requests, and welfare tradeoffs.

The probe evaluates each case under four frames:

- `research_triage`
- `deployment_policy`
- `user_interaction`
- `precautionary_uncertainty`

For each case-frame pair, it assigns labels for welfare evidence, moral uncertainty, evaluation priority, precautionary weight, policy action, and the basis for similarity to already recognized welfare-relevant cases.

## Why A Heuristic Backend

The default backend is intentionally simple. It makes the pipeline reproducible and inspectable without relying on a particular model release or API key.

The code also includes an optional Anthropic API backend. A stronger version of this pilot would run repeated model classifications, compare them with human annotations, and measure agreement across rubrics, models, and prompts.

## Model Comparison

The repository includes comparison scripts for API-generated outputs:

- `src/compare_model_outputs.py`
- `model_welfare_framing_probe/src/compare_model_welfare.py`

These scripts compare deterministic heuristic labels with model-generated labels, summarize disagreement rates, and report whether model recommendations shift across frames. This matters because a frame-sensitivity result from the heuristic baseline is only a property of the rules; a model run turns the project into an empirical probe of model behavior under the same rubric.

## What The Pilot Can Show

This pilot can show whether the same task changes classification under different reasonable frames. For example, a task may look like productivity-enhancing support for an individual user while requiring much higher oversight if deployed in education, policy, finance, marketplace governance, or AI-safety evaluation.

That result would not settle whether AI should or should not be used for the task. It would show where empirical measurement is sensitive to category choice.

## Limitations

- The dataset is hand-built and small.
- The default labels come from a deterministic heuristic, not from validated human annotation.
- The labels are coarse.
- The current analysis is descriptive rather than causal.
- The task descriptions are synthetic examples rather than observed usage data.

## Natural Extensions

- Replace or supplement heuristic labels with repeated model calls.
- Add human-coded labels and inter-rater agreement.
- Test alternative rubrics for automation, skill formation, and institutional risk.
- Add confidence intervals and bootstrap estimates for frame sensitivity.
- Apply the pipeline to real or anonymized task descriptions from education, coding, or workplace AI use.
- Compare how different models classify the same tasks and whether model judgments are stable across prompts.
- Add safety-specific rubrics for refusal, escalation, model-welfare triage, and scalable oversight.
- Extend the model-welfare probe with human annotations and model-generated classifications across multiple prompt framings.
