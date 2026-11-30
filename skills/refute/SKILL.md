---
name: refute
description: "Try to disprove a claim before you make it: a 'done', 'fixed', 'tested', 'verified' or 'no regressions'. Pins what would show the claim false, checks that each test can fail for its own reason by breaking the rule on purpose (mutation testing, with mutate.py), and has a fresh agent try to refute the claim from the evidence alone. Use for 'prove it', 'are you sure', 'is this really done', 'refute this', before closing a ticket or a PR, or when a green suite seems too easy. Not for a judgement call with no checkable answer (use council)."
---

# Refute

A claim is worth what survived the attempt to break it. A green suite proves only that
nothing it checks went red, and a test can pass for a reason other than the one it
claims. So before you say "done", try to show it is not.

## 1. Write the claim down, and what would refute it

```
CLAIM: <one sentence, as you would report it>
SCOPE: <what the claim covers: the title of the ticket, the PR, the feature>
REFUTED IF: <the observation that would make it false, concrete enough to run>
EVIDENCE: <each check, its exact command, and its output, uncut>
```

- **The evidence covers the claim's scope.** A fix to one endpoint does not verify "the
  API is fixed". Narrow the claim, or widen the evidence.
- **Three states, never two:** passed, failed, did not run. Zero inputs is "did not run",
  never a pass. An unknown is never green.
- **Run a deciding number whole.** `cmd | tail` and `cmd | head` hide counts and mask the
  exit code. State the uncut count.
- **Measure at the consumer.** A control is proven where the thing it protects refuses,
  not where the control says it refused. A UI change is proven on the running page.

If you cannot write REFUTED IF, the claim is not yet checkable. Say so instead of
claiming it.

## 2. Make each test able to fail

For every test the claim rests on, break the code it protects and require the test to go
red, **for its own reason**:

- **A deny test counts only if the allow path works.** A refusal for the wrong reason
  passes a deny test.
- **Pin the reason, not just the failure.** Assert the message or the field that names
  why, so a different failure cannot stand in for this one.
- **Prove a deletion by deleting and running the suite**, not by reading imports.

To do it repeatably, list each rule in a `mutations.json` and run `mutate.py` from this
skill's folder (its docstring has the format):

```
python <this skill's folder>/mutate.py mutations.json
```

It copies the project, applies one hand-written mutation at a time, and runs your suite
on the copy. It fails when:
- a mutation survives with no reason;
- a mutation's text no longer occurs exactly once;
- the suite exits with a code that is not a catch (a crash, or pytest's 2 to 5);
- a Python mutant does not parse;
- a survivor's reason cites a test that does not exist.

Write mutations by hand. A mutation generated from the code disappears with the rule it
was meant to witness.

## 3. Ask a fresh agent to refute it

Spawn one subagent with no access to your conversation. Give it only the claim block and
read access to the project, and this task:

```
Try to show this CLAIM is false. You did not write it and you gain nothing if it holds.
Run what you need; change nothing. Check that EVIDENCE covers SCOPE, that each check
could have failed, and that its output says what the claim says it does. Reply with one
verdict line first:
  REFUTED: <the observation, with command and output>
  HOLDS: <the strongest attempt you made, and why it failed>
  NO VERDICT: <what you could not run or reach>
Then at most 200 words.
```

Its words are evidence, not a ruling. **Reproduce a REFUTED** before you accept it. A
**HOLDS** does not raise the claim above its evidence. **NO VERDICT** means the claim is
not verified. Report it that way; never round it up to a pass.

If the harness has no subagents, do step 3 yourself last, from the claim block alone, and
say that the refutation was not independent.

## 4. Report

State the claim at the strength the evidence supports:

- the claim, narrowed if the evidence is narrower;
- each check with its command and its uncut result;
- the mutation result (`N mutations, N survived`), or that you did not run one;
- the refuter's verdict line, and whether you reproduced it.

## Stop

You are done when every test in EVIDENCE has been made to fail for its own reason (or is
listed as unmutated), the refuter returned HOLDS or its REFUTED is fixed and re-run, and
the report states the claim no wider than the evidence. A REFUTED you cannot fix means
the claim is withdrawn, not reworded.

## Known limits

- Mutation testing shows that a test notices a rule is gone. It does not show the rule is
  right.
- A survivor's citation is checked for existence (once, outside the mutated file), not
  for meaning. Read each cited case before you accept its reason.
- The refuter shares your model's blind spots. A different model widens it; nothing here
  measures how much.
- `mutate.py` copies the whole project for each run. Point `root` at the smallest folder
  the suite needs.
