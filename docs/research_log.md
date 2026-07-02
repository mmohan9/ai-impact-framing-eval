# Research Log

## Initial Question

I started from a broad question about whether concepts used in AI-policy measurement are stable across contexts. A pure "contested concepts" eval would have connected directly to my philosophy research, but it risked making the project look more like a philosophy demo than an empirical AI-policy artifact.

## Narrowed Version

I narrowed the project to AI impact framing: whether classifications of the same AI-assisted task change when the evaluation frame changes from productivity to skill formation to safety-relevant institutional deployment.

That version better connects the philosophical concern about category choice to an empirical workflow: a dataset, a rubric, a classifier, frame comparisons, and a short writeup. I later added a safety slice so the same workflow speaks more directly to evals, scalable oversight, deferral, and model-welfare triage.

## Model Welfare Extension

After narrowing the main eval, I added a focused model-welfare probe rather than making a second repo. This keeps the project unified while making the connection to moral-status uncertainty explicit.

The extension asks how the same welfare-relevant evidence changes action recommendations under research triage, deployment policy, user interaction, and precautionary uncertainty. That structure mirrors the contextualist question: the evidence matters, but the practical context helps determine which similarities are relevant.

## Baseline Choice

The first working version used a deterministic heuristic classifier. This is not the final research method I would use for a serious paper, but it makes the pipeline inspectable and runnable without an API key.

The code also includes an optional Anthropic API backend. The natural next step is to compare heuristic labels, model labels, and human labels.

## Useful Negative Result

Not every task is frame-sensitive. In the current sample, 61 of 80 tasks change on at least one classification dimension, which means 19 tasks remain stable across frames.

The stable cases matter. They keep the project from simply proving its premise by construction and help separate tasks where frame choice matters from tasks where the classification is more robust.

## Current Scope

The project is a pilot. It is meant to show a complete research loop: question, data, method, result, limitations, and next steps. It does not claim to settle labor-market, education, or governance questions.
