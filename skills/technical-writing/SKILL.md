---
name: technical-writing
description: "Write documentation and commit messages in ASD-STE100 controlled language and the Google developer documentation style guide. Use when you write or revise a README, runbook, ADR, decision record, docs page, help text or commit message, and when prose must become clearer, shorter or less hedged. Holds the sentence rules, the register rules, the commit message rules, and a lint that measures them. Not for a file that rides in every prompt (use context-safe-compaction)."
---

# Technical writing

Two standards, two jobs. Do not blend them.

- **ASD-STE100 (Simplified Technical English)** constrains the **sentence**. Aerospace
  wrote it so that one procedure reads the same way to every reader, including a reader
  who works in a second language. It is the constraint.
- **The Google developer documentation style guide** sets the **register**: how a
  document speaks to the person reading it. It is the voice.

Where the two disagree, the sentence rule wins in a procedure and the register wins in
explanation.

## 1. The sentence: ASD-STE100

- **One instruction per sentence.** Two imperatives joined by "and" become two sentences.
- **Procedural sentences: 20 words or fewer. Descriptive sentences: 25 or fewer.**
- **Imperative and active.** "Read the changelog first" beats "the changelog should be
  read first".
- **One word per meaning.** Choose `stamp` or `refresh` and never alternate. A synonym
  makes the reader look for a second thing.
- **No noun cluster longer than three words.** "the token rotation failure policy" becomes
  "the policy for a failed token rotation".
- **Keep the articles.** "the ledger", not "ledger". Telegraphic prose reads as ambiguous,
  and this is the one rule that makes a document longer.
- **Cut the hedges and the connective tissue:** *at a glance*, *precisely because*,
  *it is worth noting*, *that said*, *and kin*.

## 2. The register: Google developer documentation style guide

- **Second person, present tense.** "The picker shows 24 models", not "will show".
- **Say what the reader does, not what the interface is.** "Press Enter to send" beats
  "the Enter key is the send affordance".
- **Sentence case in every heading.** No title case, no trailing colon.
- **Never *simply*, *just*, *easy*, *obviously*, *of course*.** Each one tells a stuck
  reader that the problem is the reader.
- **Descriptive link text.** "See the router ADR", never "see [here]".
- **Expand an acronym on first use**, then use the acronym.
- **Code, paths, ids and literal values go in backticks.** A bare `~/projects` reads as
  prose and gets reflowed.
- **Prefer the Oxford comma.** Prefer "to" over "in order to".

## 3. Commit messages

Read `git log --format=%s -20` before you write one, and follow the convention the
repository already uses (conventional commits, a ticket id, an area word). Inside that
convention:

```
scope: what is true now

The failure, then the mechanism. Name the ids, the files and the numbers. Wrap at
about 72 to 85 columns. Say what you did not check.
```

- **The subject is declarative and present tense:** the new state, not the action.
  "the space after /model stops closing the menu", not "fix model picker".
- **Specific beats short.** A subject that runs past 72 characters and stays specific is
  worth more than a short one that could describe any commit.
- **The body carries the failure.** A diff shows what changed. Only the message can say
  what was broken and why this is the fix.
- **Never claim a check you did not run.** A false claim survives longer than the bug.

## 4. What is not fluff

The goal is the shortest document that **loses nothing**, not the shortest document.
Shorten these; never remove them:

- **The failure that produced the rule.** A bare imperative with no cost attached is the
  first thing a long run rationalises away.
- **A negative case:** what the rule refuses, and the one time it did not.
- **Ids, paths, commands and numbers with units.** They are the evidence.
- **A recorded correction.** Rewriting a superseded claim into the new one destroys the
  fact that the project once believed something else.

## 5. Verify

`lint.py` (in this skill's folder) measures what sections 1 and 2 assert: sentence length
against both ceilings, and the banned and weak words. It reports; it does not gate. It
exits 1 when it reports anything, so a caller can opt in to gating.

```bash
python <this skill's folder>/lint.py docs/setup.md
git log -1 --format=%B | python <this skill's folder>/lint.py -
python <this skill's folder>/lint.py --self-test
```

It strips fenced and inline code first, so a long shell line is not a long sentence. It
cannot tell an instruction from a description. It lists every sentence over 25 words and
counts those over 20. You judge which of the 21-25 word sentences are procedural.

**Before and after, on any rewrite:** list every load-bearing item (each id, absolute,
numbered step and command) and diff the two lists. A character count that fell is not
evidence that nothing was lost.

```bash
grep -noE '\b[A-Z]{2,}-[0-9]+\b|\b(never|always|must|only|not)\b|`[^`]+`' FILE | cut -d: -f2- | sort > before.txt
```

Run the same line on the rewrite into `after.txt`, then `diff before.txt after.txt`.
Every line that disappears is either moved (find it) or lost (put it back).

## Stop

You are done when the lint reports nothing you have not judged and kept on purpose, and
the before-and-after diff shows no lost item.

## Related

- `context-safe-compaction`: the same controlled language, applied to a file that rides
  in every prompt. There, rewriting is the last rung because of token cost; that ranking
  is about cost, not clarity, so it does not apply here.
