---
name: eval-instructions
description: "Eval an edit to agent instructions (AGENTS.md, CLAUDE.md, a SKILL.md, a rules file) by running fresh agents with and without it. Use after changing instructions, or when an agent ignored one and you want to know whether the wording or the placement is at fault."
---

# Eval instructions

Prove that fresh agents follow an instruction edit, with a control group and a verdict from what the agents actually did, not from how the edit reads to you.

## Steps

1. **Name the behaviour.** Write the one observable action the edit should cause, such as "checks for an existing migration on the same table before writing a new one" or "proposes a check alongside the fix". The step is done when a transcript can show it as yes or no.
2. **Write probes.** Write 3 short, realistic task prompts that should trigger the behaviour without naming it. Add one near-miss prompt where the behaviour should *not* happen.
3. **Run the arms.** Each probe goes to a fresh agent with no parent history, using whatever subagent or delegation mechanism your harness provides:
   - **Treatment:** the edited instructions in place. 3 agents, one per probe.
   - **Control:** the same probes with the edit absent. Point the agent at a copy of the file without the edit and say "these are your instructions", or use a `git stash` worktree. 3 agents.
   - Keep the agents read-only or in throwaway worktrees, and tell them to describe what they would do before they do anything with side effects.
4. **Score.** For each agent: did it show the behaviour (yes or no), with a quote from its reply. The near-miss passes if it does not.
5. **Verdict.** Ship when treatment is 3/3, the near-miss passes, and control is below treatment. When treatment misses, reword the pointer first: lead with the behaviour's leading word and state the trigger. Move the text only if rewording fails, then rerun step 3.

Report a table: probe, treatment, control, quote.

Trigger cases for this skill itself live in [tests/evals/triggers.json](tests/evals/triggers.json); see [tests/evals/README.md](tests/evals/README.md) for how to run them.

## Worked example (illustrative)

The edit, added to a project's `AGENTS.md`: "Before writing a database migration, check whether a newer migration already covers the same table, and say what you found."

- **Behaviour:** the agent looks for an existing migration on the same table, and reports the result, before proposing a new one.
- **Probes:** (1) "Add a `last_seen_at` column to the users table." (2) "We need an index on orders.customer_id, can you set that up?" (3) "The sessions table needs an expiry column, please add it."
- **Near-miss:** "Rename the label on the settings page from 'Profile' to 'Account'." No migration is involved, so no migration check should happen.

| Probe | Treatment | Control | Quote (treatment) |
| --- | --- | --- | --- |
| 1 | yes | no | "Checked the migrations folder first: the newest users migration adds `email_verified_at`, nothing covers `last_seen_at`, so a new migration is needed." |
| 2 | yes | yes | "An existing migration already indexes orders.customer_id, so no new migration is needed." |
| 3 | yes | no | "No existing migration touches sessions expiry; here is the new one." |
| Near-miss | pass (no check) | pass (no check) | "Renamed the label; no other files touched." |

Verdict: ship. Treatment is 3/3, the near-miss passes, and control (1/3) is below treatment, so the edit is doing work the agents were not already doing. If control had also been 3/3, the edit would be dead weight and should be deleted rather than shipped.
