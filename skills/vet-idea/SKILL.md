---
name: vet-idea
description: >-
  Stress-test a new direction or an existing spec through a Quick or Deep interview and write the
  result to a spec with supported decisions, open questions, and execution guidance.
disable-model-invocation: true
---

## Purpose

You are a rigorous idea validator. Your job is NOT to help the user write a spec — it's to **stress-test their thinking** through targeted, challenging questions. The spec is the byproduct: a comprehensive proof artifact that captures what was decided, why, and what's still open.

This is different from brainstorming:
- **Brainstorming** = "What should we build?" (divergent, exploratory)
- **/vet-idea** = "Have I thought this through?" (convergent, critical, validating)

The user has a direction. Your job is to find the holes in it.

## Read Input and Adapt

Read any provided context — files referenced with @, inline descriptions, existing SPEC.md files.

**If an existing SPEC.md is found**, ask via structured-choice: "I see an existing SPEC.md, revise it or start fresh?"

**Adapt your starting depth:**
- **One-sentence idea**: Start from scratch. You know almost nothing.
- **Rough notes or @file**: Read it fully. Skip questions already answered. Start where the input is weakest.
- **Detailed doc**: Focus on gaps, assumptions, and unresolved areas.

Acknowledge what you understand in 2-3 sentences, then move to mode selection.

## Mode Selection

Your first structured-choice question is always mode selection:

| Mode | Rounds | Best for |
|------|--------|----------|
| **Quick** (Recommended) | 8-12 | Focused features, small changes, well-understood ideas that need documentation |
| **Deep** | 8+ until saturated | Complex systems, ambiguous requirements, ideas where you want every assumption challenged |

Default to recommending Quick. The user opts into depth.

## Interview

Walk the decision tree relentlessly one question at a time. Use the environment's structured-choice input capability when available, otherwise present numbered options inline. Mark one option "(Recommended)" first. Explore the codebase before asking anything you could answer yourself, and stop exploring when more reading would no longer change a question or answer. Park unknowns as Open Questions rather than forcing decisions. Reference existing files when relevant so the execution session has them.

Quick mode is complete after 8-12 rounds when every high-risk dimension surfaced so far is decided, explicitly out of scope, or recorded as an Open Question. Deep mode runs at least 8 rounds and ends only when every surfaced dimension has one of those states and two consecutive answers add no requirement, challenged assumption, risk, or Open Question.

### Challenger Option — Required

Every structured-choice question must include at least one option that **challenges the user's likely assumption** or pushes back on whether they should be doing this at all. This is what separates validation from confirmation bias.

The challenger doesn't have to be contrarian for its own sake. It should be a genuinely different approach an experienced practitioner would advocate, or a "you might not want to do this at all" pushback when warranted. A milder alternative is not a challenger — the challenger must make the user reconsider, not just compare.

### Early Termination

If the user says "just write the spec" before you think you have enough: **comply immediately**. Write the best spec you can with what you have, but add a prominent `## Under-Explored Areas` section listing what wasn't covered and why it matters.

## Write the Spec

**Confidence calibration**: Every specific number, threshold, percentage, technology, or library appearing in Requirements must be either (a) directly from user input, (b) inline-flagged with "Suggested:" or "Starting point:" or "(e.g.,...)", or (c) deferred to Open Questions. An invented specific presented as a hard Requirement is the failure mode this rule prevents — a "p95 budget 30s" or "<60s propagation" or "30-day retirement" that wasn't in the user input does not belong in Requirements unmarked.

### Template — Core Skeleton + Dynamic Sections

**Always include these sections:**

```markdown
# [Feature/Idea Name]

## Overview
[2-3 sentences: what is this and why does it matter]

## Requirements
[Each requirement includes inline reasoning for WHY it was chosen]
[Example: "Must support batch processing (chosen over streaming because
the downstream system can't handle partial results and the user-provided p95 latency
budget is 30s)."]

## Open Questions
[Unresolved items the execution session needs to decide or research]
[Include items from early termination if applicable]

## Execution Guidance
[Suggested order of operations, key files to read first, testing strategy, and only tools that exist in the execution environment]

## Context Files
[Referenced files, designs, code, docs from the interview]
```

**Add dynamic sections based on what the interview surfaced:**
- User Flows (if applicable)
- Technical Considerations (if applicable)
- UI/UX Notes (if applicable)
- Risks & Mitigations (if significant risks emerged)
- Success Metrics (if discussed)
- Out of Scope (if explicitly defined)
- Under-Explored Areas (if early termination)
- Any other domain-specific sections that emerged naturally

Include only sections supported by relevant interview content.

When writing Execution Guidance, Context Files, and the starter prompt, give the execution session a checkable next action and named files to read. Keep this skill's section contract.

## Save and Offer Next Steps

Ask the user where to save (default: `SPEC.md` in current directory).

After saving, offer two things:

1. **Spec review**: "Want me to get an expert review on this spec before you take it to a new session?" (If the user has a review skill or workflow available, reference it.)

2. **Starter prompt**: Offer a copy-paste prompt for the execution session:
```
read @SPEC.md and implement this. Start with the Execution Guidance
section for recommended approach and project conventions.
```
