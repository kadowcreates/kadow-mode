---
name: rules-review
description: "Review the rules that govern an agent system from first principles: the rule files every prompt loads, agent instructions, process and workflow docs, and the exceptions register. Grade every unit against one stated purpose, give it a verdict (keep, change, merge, promote, demote, cut), ask the unsure ones one at a time, apply only on the owner's go on the whole layer, and check each edit's dependents first. Use for 'review the rules', 'rules audit', 'are these rules still needed', 'the rules file is over its inject cap', or after an incident traced to a rule nobody followed."
---

# Rules review

A rule earns its place only if it makes the system work better at what it is for. Every rule
in a file the agent loads costs context on every turn, and a rule that reads as covered when
nothing enforces it is worse than no rule. The review cuts what does not serve the purpose,
fixes what contradicts it, and moves each rule to one home, without dropping a rule that a
real incident still needs.

Steps 0 to 3 change nothing. The rule files are edited only in step 4, after the owner's go on
the whole layer.

## 0. State the purpose first

Write one sentence the owner confirms: what the governed work must achieve. Then derive three
to six **must-be-trues** from it. For example, if the purpose is "the work the owner asks for
is delivered, works where the owner uses it, and costs the owner no attention they did not choose to spend",
the must-be-trues might be:
1. proven at the consumer;
2. checked at dependents;
3. loud the same day;
4. attributable;
5. one-way doors stay the owner's.

Every verdict below cites one of these. A rule that serves none is a cut candidate.

## 1. Inventory, measured

List every rule home and what loads it: which harness reads it, at session start or on demand,
and its size against any inject cap. Typical homes: the global rules file, per-project agent
instructions, a process doc, a workflow index, an exceptions or risk register, the harness
list. Record lines and characters per file; this is the baseline.

Group the homes into **batches** the owner can read in one sitting (one host or one repo per
batch). A unit is one section, one numbered rule, one workflow row or one register row.

## 2. Five answers per unit

| Question | What to record |
|---|---|
| Serves | Which must-be-true, against which incident (an ID or a date). No incident and not an owner decision: say so |
| Enforced | The enforcer by name (hook, gate, test, CI check) and that it is wired, or "written". A written rule that reads as enforced is a finding |
| Where it checks | At the dependent (where the harm lands) or only at the change |
| Fired | Has the enforcer refused anything, and was it right? Count refusals; sample real catches against noise |
| Cost | Lines in every prompt, seconds per commit, attention per refusal |

Then a verdict, marked `sure` or `unsure`:

| Verdict | When |
|---|---|
| **keep** | It serves a must-be-true and nothing else says it |
| **change** | It serves one but its words contradict another rule, the code, or how work actually runs |
| **merge** | Two units guard one harm: one survives with every incident |
| **promote** | A lower layer (a memory, one agent's notes) holds a rule every harness needs |
| **demote** | A rule only one tool or folder needs: it moves to that tool's doc or a skill loaded on demand |
| **cut** | Serves nothing, describes a retired system, or duplicates a home |

## 3. Lenses that decide most cases

- **First principles, then best practice.** Derive each rule from the purpose and the
  must-be-trues first, then check it against established practice (a named standard, a
  widely used tool's documented way). Where one exists and fits, use its shape and names
  rather than a home-grown one, and cite it. Where none exists, which is common at the edge
  of what agent systems do, say so plainly: label the rule "no established practice; derived
  from <must-be-true>", measure it like any other, and revisit it when a practice emerges. A
  missing standard is never a reason to drop a rule, and a standard that does not fit is
  never a reason to keep one.
- **One home per rule.** Lower layers point; they never restate. A restated rule drifts.
- **The code wins.** Where a rule and the code disagree, check the code, then fix the rule.
- **Every rule names its enforcer or says it is guidance.** Audit by the enforcer being wired,
  never by the prose existing.
- **A gate earns its place.** A gate is judged by what it caught against what it wrongly
  refused. An agent proposes one only for a harm that happened or one the owner names; a gate
  or process the owner designed, or took from a standard they chose, needs no incident.
- **A check with no harm behind it is a cost, not a safeguard.** Defensive checks with no
  incident make the system slower and harder to debug: drop or bound them. Rules that say the
  same thing two or three times, in capitals, get compacted (the `context-safe-compaction`
  skill), never trimmed by dropping a rule.
- **Contradiction is a finding.** "When in doubt, ask" against "reversible work is finished
  without asking" is one rule too many; resolve to the narrower one.
- **Dependents of the rule text.** Code, tests and other docs cite rules by number or quote
  them. Keep numbers stable ("Merged into rule 6") rather than renumber.

## 4. Ask, plan, get the go, apply

1. Write each batch as a table (unit, serves, enforced, verdict, confidence, why) in one file
   per batch. Unlisted means keep.
2. **Ask the unsure verdicts one at a time**, each with the choices, what each costs, and a
   recommendation first. Record the answer in the batch file before the next question.
3. **Review the whole layer before applying any batch.** A later batch can change an earlier
   verdict.
4. Show the final plan: every change, the drafts, the expected before and after sizes. Apply
   only on an explicit go on the whole plan.
5. Before each edit, find its dependents: `grep` for the rule's number, heading and key phrase
   across code, tests, skills and docs, and update them in the same change.
6. Apply in the system's own way: worktree, pre-commit check, pathspec commit, push. A protected
   rule file the agent cannot write gets a draft and the owner's one-line command to swap it in.
7. Match the live file's line endings in every draft; a swap that rewrites every line hides the
   real diff.
8. A gate that refuses the change: quote the refusal word for word, name the gate, and ask.
   Never reach the same result another way.

## 5. Report

Before and after: rule files, lines and characters per file, units per verdict, rules now with
a named enforcer, the written-only rules left (each is a candidate for the hooks layer), and
what is held for the owner. List the commits.

Rules move, so memories that restated them are now stale: run `memory-review` next.
