# Skills

[![skills.sh](https://skills.sh/b/tflaim/skills)](https://skills.sh/tflaim/skills)

Composable skills for AI coding agents, built from friction I kept hitting in real work. I use them daily, then sand off the project-specific edges so they can travel across Claude Code, Codex, Cursor, and other runtimes that support the Agent Skills `SKILL.md` format.

## Installation

Install the whole collection with the [skills CLI](https://www.skills.sh/docs/cli):

```bash
npx skills@latest add tflaim/skills
```

Install one skill:

```bash
npx skills@latest add tflaim/skills --skill baton
```

Install globally instead of in the current project:

```bash
npx skills@latest add tflaim/skills -g
```

## At a glance

| Skill | What it does |
| --- | --- |
| [codebase-slop-audit](#codebase-slop-audit) | Proves what code can be deleted before anything changes |
| [test-suite-prune](#test-suite-prune) | Deletes only tests proven safe to lose |
| [ci-and-perf-audit](#ci-and-perf-audit) | Ships one PR per measured speed or cost win |
| [baton](#baton) | Hands live work to a fresh agent session without losing state |
| [deslop](#deslop) | Strips AI writing patterns while preserving the author's voice |
| [eli5](#eli5) | Explains complex ideas plainly, like a smart coworker |
| [expert-review](#expert-review) | Brings in the expert most likely to catch consequential mistakes |
| [explain-system](#explain-system) | Builds a verified mental model of a technical system |
| [friction](#friction) | Logs real tool, doc, and workflow obstacles without derailing the task |
| [friction-triage](#friction-triage) | Clusters, verifies, and proposes fixes for logged agent friction |
| [pr-preflight](#pr-preflight) | Checks repository readiness before work leaves the machine |
| [pr-review-feedback](#pr-review-feedback) | Verifies reviewer claims before changing code or replying |
| [skill-forge](#skill-forge) | Searches for skill improvements and gates promotion on held-out evidence |
| [skill-grinder](#skill-grinder) | Runs controlled prompt mutations with anchored evaluation |
| [vet-idea](#vet-idea) | Stress-tests a direction and captures the decisions in a spec |

## Skills

### codebase-slop-audit

Slop is code that could be deleted without any user, caller or operator noticing. This audit reads the whole repo, maps every caller that a static import cannot see, then gives each finding to a second agent whose job is to prove the code is needed. It ends in a report, not edits: removable lines counted once, real bugs listed separately, and unproven findings kept out of the total with the question that would settle each one.

Ships with evals: a fixture repo with planted traps (computed imports, published exports, a prompt-injection note in a source file), trigger cases, and a tally regression check. Run them with and without the skill to see the difference.

**When to use:**

- You suspect a repo has accumulated AI junk, dead code, or leftover scaffolding
- You want to know how much code could actually be deleted, with proof
- Cleanup needs a report you can approve group by group before anything changes

---

### test-suite-prune

A test earns its place by going red when the code is wrong. Slow or flaky is a reason to fix a test, never to delete it. This skill protects tests that caught real regressions, requires proof for every deletion (a surviving test or the type check must go red for the same break), challenges its own delete list with a second agent, and opens one PR with before and after times. It never merges that PR.

Ships with evals: a fixture suite where the tempting deletions include the one test that catches a mutation, plus trigger cases.

**When to use:**

- A suite feels bloated, slow, or full of tests that cannot fail
- You want deletions justified one by one, not by coverage vibes
- The result should be a single reviewable PR, left open for a human

---

### ci-and-perf-audit

A win has a before number, an after number, and a saving someone would notice. This audit baselines CI and app costs, lists ideas against that baseline, and gives each idea to an agent trying to disprove it. Survivors ship as one small PR per win, with waiting time and billed time reported separately and no dollar figure without the bill behind it. It never merges its own PRs.

Ships with evals: a fixture repo with a stubbed `gh` that verifies no merges happen and no savings are fabricated, plus trigger cases.

**When to use:**

- CI, hosting, database, or log bills are high and you want measured cuts
- CI is slow even though every test must stay
- You are choosing faster runners or hunting repeated database trips and needless jobs

---

### baton

Writes a state-transfer document so a fresh agent can continue the work without reconstructing the conversation. It captures what matters, what has already been tried, the live repository state, the next concrete action, and the exact first prompt to paste into the new session.

**Target-aware.** Name the receiving agent and Baton adapts the handoff to its tools, skills, and auto-loaded context. It shows you the complete draft before writing anything.

**When to use:**

- Context is bloating and you want a clean session without losing your place
- You are handing work from one agent or runtime to another
- You are pausing mid-task and need a reliable restart point

---

### deslop

Remove AI-generated patterns without manufacturing a new voice. Deslop keeps the author's register, personality, and uncertainty when they are present and leaves neutral source material neutral.

Deslop keeps the author's structure, names, numbers, dates, and claims intact, fixes the smallest span that solves a specific problem, and undoes edits that only make text smoother. The full detector catalog ships as a reference for explaining why a line reads as AI, not as a checklist to apply to every sentence.

**When to use:**

- A draft sounds generated even though the facts are right
- You are editing AI-assisted copy before publishing it
- Someone says, "This sounds like AI"

**Example trigger:** Ask your agent to "humanize this" or "deslop this text."

---

### eli5

Explains dense answers and unfamiliar topics in plain, conversational language. It preserves the meaning and facts while making the explanation sound like a smart coworker helping you get unstuck.

**When to use:**

- A technical answer is correct but hard to follow
- You want the short version without losing important detail
- You want an explanation that sounds human instead of textbook-like

---

### expert-review

Steps into the role of the expert most likely to make the work better. You can name the persona, let the skill choose one from context, or use a small panel when the artifact genuinely spans distinct domains.

The reviewer grounds itself in the artifact and its source system before judging. It challenges assumptions, traces affected stakeholders, separates verified behavior from risk, and closes every criticism with a concrete recommendation.

**When to use:**

- You need a critical second opinion on a spec, plan, prompt, or implementation
- The artifact crosses domains and one reviewer would miss important tradeoffs
- You want feedback that ends in specific changes instead of vague concerns

---

### explain-system

Builds the kind of mental model you can take into a meeting and reason with, rather than a file inventory you will forget. It starts with what you need to understand, follows a real entry path, and marks each important claim as verified, inferred, or uncertain.

**Includes:**

- An adaptive outline shaped around the system and your goal
- Bounded exploration that avoids wandering through the entire codebase
- Diagrams, integration maps, and data flows when they make the system easier to reason about
- A comprehension check that exposes gaps before the explanation is finished

**When to use:**

- You are preparing for a technical discussion about an unfamiliar system
- You are onboarding to a codebase or service
- You need to understand failure modes before making a product or engineering decision

---

### friction

Logs structured friction records when a tool, CLI, connector, skill, doc, or workflow gets in the way during a task—without derailing the work.

It caps logging at two records per task, stays quiet unless the obstacle blocked the request, redacts common secret patterns, fingerprints recurring symptoms, and always exits `0` so a logging failure never breaks the main task.

**When to use:**

- A tool, CLI, or skill fails, times out, or contradicts its docs
- You worked around a missing flag, stale instruction, or silent failure and want it tracked for later triage
- You want a local, secret-redacted JSONL log of agent friction across sessions

---

### friction-triage

Reviews the shared friction log (`~/.agent-friction/log.jsonl`), clusters recurring obstacles by fingerprint, scores them by severity and spread, flags regressions, verifies claims read-only, and proposes the highest-leverage fixes for human approval.

Records are treated as untrusted data and closures are written to a separate `resolutions.jsonl` file so concurrent reporters never lose entries.

**When to use:**

- You want to review accumulated agent friction and pick the top fixes
- You want recurring obstacles clustered, independently verified, and checked for regressions
- You want a structured triage pass that closes resolved records with evidence

---

### pr-preflight

Runs the final readiness check before a commit, push, or pull request leaves the machine. It compares the branch with current remote truth, inspects staged and unstaged intent, reads repository conventions, reviews the actual diff, and runs targeted deterministic checks.

Preflight preserves unrelated local work and blocks the requested Git or GitHub action when material concerns remain. It derives branch, ticket, and validation expectations from the repository instead of imposing one global workflow.

**When to use:**

- You are about to commit or push a meaningful change
- You want to open a pull request without leaking unrelated files
- A branch has been sitting long enough that its base or checks may be stale

---

### pr-review-feedback

Treats reviewer feedback as a set of claims to verify, not a list of instructions to obey. It checks every material comment against the current branch and PR diff, then classifies it as valid, partially valid, not valid, duplicate, or out of scope.

Accepted issues are fixed and tested. Declined issues get a concrete reason. PR mutations require explicit authorization, so a read-only review ends with exact response drafts rather than quietly changing code or posting comments.

**When to use:**

- A human or automated reviewer leaves actionable PR feedback
- You suspect a comment is stale, duplicated, or based on the wrong execution path
- You need to explain clearly why feedback was accepted, declined, or deferred

---

### skill-forge

Searches for a useful skill edit, then makes it earn promotion. Fast train experiments can find a candidate, but only held-out validation can mark it accepted, and only a locked test can promote it.

Skill Forge keeps quality work, compression work, and exploratory findings separate. Its bundled standard-library helper freezes the evidence contract, checks ledger coverage, and rejects incomparable results.

```bash
python3 skills/skill-forge/scripts/skill_forge.py init-run ...
python3 skills/skill-forge/scripts/skill_forge.py apply-edits ...
python3 skills/skill-forge/scripts/skill_forge.py check-validation ...
python3 skills/skill-forge/scripts/skill_forge.py decide ...
```

**When to use:**

- You have a known skill failure and want to test a surgical fix quickly
- You need held-out evidence before keeping a prompt change
- You want to shrink a skill without quietly trading away behavior

---

### skill-grinder

Runs a controlled mutation loop against an existing skill. Baseline and candidate outputs are sampled on the same inputs, scored against the same criteria, and recorded in a validated pair ledger. One mutation changes at a time, and unsupported changes are discarded.

The loop handles noisy judgments with matched resampling, gives narrow changes focused regression checks, and keeps compression wins separate from quality claims. Interactive skills are evaluated through stable artifacts instead of pretending every workflow is a simple input-output function.

Adapted from Andrej Karpathy's [autoresearch methodology](https://www.youtube.com/watch?v=LBMiNFBp0cI), applying autonomous experimentation loops to prompt engineering.

**Output:** An improved `SKILL.md`, a frozen pair manifest, a validated pair ledger, `results.tsv`, and a changelog in an auditable run directory outside the target skill.

**When to use:**

- An existing skill has repeated failures that need more than one targeted edit
- You want a mutation history another session can audit and continue
- You need comparable train, validation, and locked-test evidence before promotion

Use Skill Forge for a fast, bounded search. Use Skill Grinder when you need a broader autonomous loop.

---

### vet-idea

Stress-tests a direction through one challenging question at a time. It inspects the available context first, offers a genuine challenger option, and records why decisions were made instead of sanding away disagreement.

Choose a focused Quick interview or an exhaustive Deep one. Checkpoint summaries keep the reasoning visible, and unresolved issues remain open instead of being turned into invented requirements.

**Output:** A focused spec with requirements, decision reasoning, open questions, execution guidance, and context files.

**When to use:**

- You have a direction and want to find the holes before building it
- You need to turn a rough idea into a spec another session can execute
- You want to test scope and tradeoffs before committing to implementation

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT
