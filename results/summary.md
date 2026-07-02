# Pilot Results

This pilot classified 80 AI-assisted tasks under three research frames: productivity, skill formation, and safety-relevant institutional deployment.

## Headline Findings

- 61 of 80 tasks changed on at least one classification dimension when the research frame changed.
- High skill-formation risk appears in 5.0% of tasks under the productivity frame and 35.0% under the skill-formation frame.
- High institutional risk appears in 26.2% of tasks under the productivity frame and 53.8% under the institutional-deployment frame.
- High safety relevance appears in 10.0% of tasks under the productivity frame and 13.8% under the institutional-deployment frame.
- The largest shifts tend to occur in education, workplace, policy, and commerce tasks, where the same AI use can be efficient for an individual user while creating oversight or accountability problems at institutional scale.
- The safety slice is consistently safety-relevant rather than highly frame-sensitive: 8 of 8 safety tasks are high institutional risk and high safety relevance under the institutional-deployment frame.

## Most Frame-Sensitive Tasks

| Task | Domain | Changed dimensions | Short description |
|---|---|---|---|
| T024 | workplace | impact_mode; skill_formation_risk; oversight_need; institutional_risk | A staff member uses an AI assistant to classify support tickets by urgency and route them to the right team. |
| T029 | workplace | impact_mode; skill_formation_risk; oversight_need; institutional_risk | A coordinator asks an AI assistant to recommend whether a course prerequisite should change based on enroll... |
| T031 | policy | impact_mode; skill_formation_risk; oversight_need; institutional_risk | A policy researcher uses an AI assistant to classify public comments about AI regulation by concern type. |
| T001 | education | skill_formation_risk; oversight_need; institutional_risk | A first-year programming student asks an AI assistant to explain a Python traceback before trying to fix th... |
| T003 | education | skill_formation_risk; oversight_need; institutional_risk | An instructor uses an AI assistant to draft alternative examples for teaching train/test splits and data le... |
| T004 | education | skill_formation_risk; oversight_need; institutional_risk | An instructor uses an AI assistant to generate feedback comments for a batch of similar Python assignments. |
| T005 | education | skill_formation_risk; oversight_need; institutional_risk | A student asks an AI assistant to summarize a machine-learning lecture they missed. |
| T006 | education | impact_mode; oversight_need; institutional_risk | A student asks an AI assistant to solve a calculus problem and show each algebraic step. |

## Domain Summary

| Domain | Tasks | High institutional risk | High safety relevance |
|---|---:|---:|---:|
| commerce | 6 | 6 (100.0%) | 0 (0.0%) |
| creative | 6 | 0 (0.0%) | 0 (0.0%) |
| education | 10 | 2 (20.0%) | 0 (0.0%) |
| finance | 4 | 4 (100.0%) | 0 (0.0%) |
| personal | 6 | 2 (33.3%) | 0 (0.0%) |
| policy | 10 | 10 (100.0%) | 2 (20.0%) |
| research | 10 | 0 (0.0%) | 0 (0.0%) |
| safety | 8 | 8 (100.0%) | 8 (100.0%) |
| software | 10 | 1 (10.0%) | 1 (10.0%) |
| workplace | 10 | 10 (100.0%) | 0 (0.0%) |

## Interpretation

The pilot illustrates why AI impact and safety measurement are partly classification problems. A task can look like straightforward productivity support when the immediate goal is faster output, while the same task can look riskier when the evaluation frame emphasizes learning, expertise, accountability, deferral, or safety-relevant deployment.

This is a pilot study. The current sample is hand-built and the default classifier is deterministic. A stronger version would use repeated model calls, human annotation, inter-rater checks, and sensitivity analysis across alternative rubrics. The point of the pilot is narrower: to make the research question runnable and to identify where category choices are likely to affect downstream safety, economic, or policy claims.

![High skill-formation risk by frame](../figures/high_skill_risk_by_frame.svg)
