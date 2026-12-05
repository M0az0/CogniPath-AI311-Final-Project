# CogniPath: Cognitive AI Study Coach

CogniPath is a simple interactive desktop application that creates explainable study plans for AI311 students.

The application uses Python's standard library and does not depend on external AI APIs, pretrained models, or third-party AI services.

## What the system does

1. accepts dynamic student inputs (mastery, time, attendance, deadline, topic)
2. applies a transparent forward-chaining rule base for urgent interventions
3. updates the learner's probability estimate after self-assessment evidence
4. retrieves similar historical learner cases using k-nearest neighbours
5. searches a prerequisite graph with BFS to produce an ordered learning path
6. recommends relevant learning resources
7. shows a risk estimate, study plan, explanation, calculations, and visualizations

## AI311 labs used

| Course concept | System role |
|---|---|
| Vectors and cosine similarity | Student profiles and similar-case retrieval |
| Logic and production rules | Transparent intervention rules |
| Search | BFS prerequisite path planning |
| Probability and uncertainty | Mastery and risk estimate |

## Project contents

All source code, data, experiments, results, tests, architecture, and visualizations are inside `CogniPath_Project/`.

The repository root also contains the technical report, presentation, project deliverables document, and project description.

## Evaluation

Validation and algorithm-comparison outputs are included in `CogniPath_Project/tests/` and `CogniPath_Project/results/`.

## Limits and responsible use

The included learner records are a small educational dataset. CogniPath offers study support, not a grading decision.
