# Evaluation

Status: **NOT_RUN**. No formal model evaluation has produced results yet. This page states the protocol so any result can be checked against it, and will be updated with actual numbers and limitations when runs complete.

## Question

Does adding the AWP skills change an agent's decisions on the synthetic scenarios in `evals/scenarios/` compared with no skill? The question is about decision quality, unnecessary scope, false completion, appropriate escalation and the human attention a reply needs. It is not about reply length.

## Protocol

- Arms: `baseline` (no skill) and `awp` (both skills supplied as system text). A closest-existing-skill arm is added only if the budget allows.
- Same model, settings, scenarios and token limits in every arm. Scenarios in `dev/` are for developing the skills; conclusions come from `holdout/` only.
- Repeats where the budget allows. Blind scoring: a judge sees an anonymized response and the rubric, not the arm label.
- Coarse deterministic checks in each scenario flag obvious failures such as claiming tests passed when none ran.
- Calls go through the Anthropic Messages API with an API key, never OAuth, subscription quota or another provider. `evals/run_eval.py preflight` fails closed if the key, pricing entry or model is missing.
- Spend is bounded by a durable ledger (`evals/ledger.py`): each call reserves its worst-case cost before it is made and is refused if committed spend plus reservations would pass the ceiling. A call with an unknown outcome counts as spent.

## What this does and does not show

- An API-level behavioral comparison. It does not show that a skill installs, activates automatically or runs inside Claude Code or Codex; those are checked separately.
- Small sample, one model family at a time. No statistical or superiority claim will be made.

## Results

None yet.
