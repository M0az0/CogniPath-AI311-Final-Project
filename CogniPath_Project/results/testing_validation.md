# Testing and Validation Results

| ID | Scenario | Class | Expected system behavior | Result |
|---|---|---|---|---|
| T01 | High mastery, time, attendance | Normal | Low risk and complete plan | Pass |
| T02 | Low mastery, incorrect self-check | Challenging | Bayesian posterior decreases | Pass |
| T03 | Low mastery, 2-day deadline | Challenging | Urgent core-review rule fires | Pass |
| T04 | Low attendance | Challenging | Catch-up rule fires | Pass |
| T05 | Missing prerequisite | Challenging | Foundation-first rule fires | Pass |
| T06 | Low mastery and one hour | Challenging | High-risk and micro-session rules fire | Pass |
| T07 | New mixed decimal profile | Previously unseen | Valid posterior, path, and retrieval | Pass |
| T08 | All zero boundary values | Boundary | Valid bounded probabilities | Pass |
| T09 | Maximum readiness values | Boundary | Valid bounded probabilities | Pass |
| T10 | High mastery but poor support evidence | Challenging | Combined evidence evaluated | Pass |
| T11 | Mastery = 1.2 | Invalid | Input rejected | Pass |

The automated suite verifies ten valid scenarios and one invalid scenario. Every valid case produced a probability within [0,1], a BFS plan ending in the target topic, and six attention-resource scores.
