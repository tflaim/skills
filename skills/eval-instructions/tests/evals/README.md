# Eval fixtures

`triggers.json` holds routing cases for this skill: prompts that should
trigger it and near-misses that should not. Run each prompt against a fresh
agent with the skill installed and check whether it is selected; the
near-misses matter as much as the positives, because an instruction-eval
skill that fires on every documentation task is noise.

For the behaviour eval itself, follow the steps in `../../SKILL.md`:
3 probes plus 1 near-miss, treatment versus control, ship only when
treatment is 3/3, the near-miss passes, and control is below treatment.
