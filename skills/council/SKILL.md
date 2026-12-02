---
name: council
description: "Convene a council of six subagents for the most truthful answer and the best combined path on a judgement call: a critic, an optimist, an analyst, a skeptic and a pragmatist argue it from fixed angles without seeing each other, then a synthesizer combines them, settles disputes from the files and lays out one path. The main agent reports the result and names every dissent and failed voice. Use for 'convene the council', 'get a second opinion', should we build X, is this idea worth adopting, which of two designs, is this closure real. Not for a factual lookup, a code edit or anything with a checkable answer: run the check instead."
---

# Council

The council's goal is the **most truthful answer** to a question and the **best path**
forward, combined from every angle. Five voices argue it from fixed angles without seeing
each other; each one sees part of the truth. A sixth, the synthesizer, puts the parts
together, settles disputes against the files, and lays out one path that takes the best
of each voice.

You, the main agent, convene it and report the result. You do not judge it: you wrote
the question, so you are the one most likely to read your own framing back into the
answers. Keep your hands off the reports for the same reason.

## When to convene it

Convene when the answer is a **judgement** and being wrong is expensive:

- A design or approach with more than one defensible answer.
- An idea, before you adopt or decline it.
- A closure or "done" claim you are not sure is real.
- You notice you are about to argue with yourself.

**Do not convene it** for a factual lookup, a code edit, a schema question or anything with
a checkable answer. Five opinions about a fact are worse than one measurement. Run the
check, and stop.

## 1. Resolve the work item, and write your baseline

The council reads only what you name. Fill this block. If a field is missing and you
cannot find it, ask the owner one question; do not spawn yet. An empty CONTEXT is a
refusal, not a default: the voices can only reason about what they are given.

```
WORK_ITEM: <one-line title>
PROJECT_ROOT: <absolute path the voices read from>
QUESTION: <the decision, as one question>
SCOPE: <what to judge: risk, design, ship-readiness, worth doing...>
REQUIRED_READS (absolute paths; read these before any opinion):
  - <file or dir>
CONTEXT: <for an idea, its raw text and what already exists nearby;
          for a design choice, both options stated concretely>
RECORD: <path of the record file, outside PROJECT_ROOT>
WORD_CAP: <optional; words per voice report, 400 when omitted>
```

Raise WORD_CAP when the question spans many items: at 400 words, a voice judging 26
items has about 15 words for each. The synthesizer's cap is twice WORD_CAP. Never lower
it below 400.

Keep records in one folder that lasts, not a temp folder: baseline against result only
means something across many runs. A record quotes the files it judged, so keep it out of
any public repo when those hold private paths or names.

Then create the record file with two lines, **before any voice runs**:

```
QUESTION: <the question>
BASELINE: <your own answer in one or two sentences, as you would give it alone>
WORD_CAP: <only when the block raised it>
```

The baseline is how the council earns its cost. Comparing it with the result shows
whether six agents told you anything one would not have.

## 2. The panel

Every voice's identity is in [IDENTITIES.md](IDENTITIES.md): a shared conduct block, then
what each voice owns, its three moves, its failure mode, and the neighbour's job it stays
out of. Tune voices there, never in the task text.

| # | Voice | Owns |
|---|---|---|
| 1 | critic | why the answer fails |
| 2 | optimist | why the answer works |
| 3 | analyst | the evidence: known, assumed, missing |
| 4 | skeptic | the question itself: hidden assumption, reframe |
| 5 | pragmatist | the path: smallest real version, effort, reversibility, first steps |
| 6 | synthesizer | the result: the truth combined and checked, and one best path |

Each task is the filled block, the conduct block and that voice's block, pasted whole.

**Give each voice a fresh subagent.** One that inherits your conversation is not
independent. **Make voices read-only** where the harness offers a subagent type without
edit tools; otherwise "Do not act" in the conduct block is the only guard, and the report
says so. A type without edit tools may still have a shell (Claude Code's `Explore` does),
so it is read-only by prompt, not by tools. The synthesizer needs to write one file, the
record, on Route A only.

## 3. Run it

Use your harness's subagent tool. Pick the route by what the harness can do:

**Route A: voices send to the synthesizer** (the harness lets one subagent message
another, as Claude Code's `SendMessage` does with the id a spawn returns). The reports
never pass through you, and one agent hands back instead of six.

1. **Spawn the synthesizer first.** Add to its task: "Five voice reports will arrive as
   messages headed `--- <VOICE> ---`. Acknowledge in one line and end your turn; you are
   resumed as each arrives. When all five have arrived, or the main agent tells you which
   failed: append each report verbatim to RECORD under its header (a failed voice as one
   line `FAILED: <reason>`), then your synthesis under `--- SYNTHESIS ---`, and reply with
   the synthesis. If fewer than 3 voices answered, write the reports, skip the synthesis,
   and reply with which voices failed."
2. **Spawn voices 1-5 in parallel.** Add to each task: "Send your whole report to agent
   `<synthesizer id>`, headed `--- <VOICE> ---`. Then reply to the main agent with one
   line: sent, or why not." Never put one voice's output into another voice's task.
3. **Watch for failures, not reports.** When a voice ends without sending, message the
   synthesizer `<VOICE> failed: <reason>`. Do not read or relay the reports.
4. **If a voice hands its report back to you instead of sending it, or the synthesizer
   does not wake when a report arrives, switch to Route B** for the whole run. A
   half-relayed run is the worst of both.

**Route B: you relay** (subagents cannot message each other, or results only return to
the parent). Spawn voices 1-5; wait for all five. Append each report to RECORD verbatim
under its header, or `FAILED: <reason>`. If 3 or more answered, spawn the synthesizer
with the five reports pasted unedited, and append its synthesis under `--- SYNTHESIS ---`.
You are a courier, not an editor.

**Route C: no subagents at all.** The council cannot run with independent voices. Say so
and stop; one agent playing six roles in one context is not a council.

Which route per harness, as of 2026-11-29. Only the Claude Code row comes from a run; the
rest come from each harness's docs (re-check yours; this moves fast):

| Harness | Route | Read-only voices |
|---|---|---|
| Claude Code | B: run, 2026-11-29 (A failed, see below) | `Explore` type, which still has a shell |
| Antigravity | A, docs only (message a peer by its conversation id) | `tools` allowlist only |
| Grok Build | B (peer messaging not documented) | built-in `explore` type |
| Cursor | B (results return to the parent) | `readonly: true` |
| Codex CLI | B; fresh context per subagent not documented | none: inherits the parent's sandbox |
| Gemini CLI | B; parallel runs not documented | `tools` allowlist only |

Claude Code, measured 2026-11-29: Route A delivered 1 of 5 reports. The harness tells a
subagent that its hand-back is the only way a result reaches its caller and not to also
`SendMessage`, so four voices handed back to the main agent; the fifth sent to a
synthesizer that had ended its turn and was not woken.

Sources: [Antigravity](https://antigravity.google/docs/subagents/),
[Grok Build](https://docs.x.ai/build/features/subagents),
[Cursor](https://cursor.com/docs/agent/subagents),
[Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents),
[Gemini CLI](https://geminicli.com/docs/core/subagents/).

A harness may cap how many subagents run at once. Queued voices are still independent:
independence means they never see each other's output, not that they run together.

On every route the synthesizer works only from reports it received. Telling it to "check
what the others said" makes it invent an agreement that never happened. That is the one
failure this shape exists to prevent: **no fake edges**.

## 4. Check the record

Run the check before you report anything, with the path of this skill's folder:

```
python <this skill's folder>/check_council.py <RECORD>
```

It confirms every voice answered or is marked failed, each report fits its cap (the
record's WORD_CAP plus 50 words of slack, 400 when it has none), the
synthesis has its four sections and its COUNTS line, and it cites no voice that failed.
It prints the numbers for the report. **It checks the record's form, not its truth:** a
well-formed record of confident nonsense passes. Exit 1: fix what it names (re-run a voice, or ask
the synthesizer to correct its synthesis), or report the problem with the result.

## 5. Report it

Tell the owner, in this order:

1. The **numbers** the check printed: voices answered N/5, and agreed / disputed /
   settled / open / single-voice counts.
2. The synthesizer's **truth** section: what is agreed, what was disputed and how it was
   settled, and what is still open with the check that would settle it.
3. The **best path**, verbatim.
4. Each voice that **dissented** from the path, one line each: the voice, and the point
   the path gave up.
5. Each voice that **failed**, and that the result is one-sided without it.
6. **Baseline against result:** did the council change your own answer, and which voice
   raised the point that changed it? "No change" is a valid and useful answer.
7. The RECORD path.

Do not paste the five reports; they are in the record. Do not report a split council as
unanimous: that turns a split into false confidence, which is worse than not asking.

## Stop

The council is done when the check exits 0 (or each problem it names is in the report)
and the owner has the report above. It does not act on the path. Acting is a separate
step, and a one-way door still needs the owner's go.

## Known limits

- **A voice can fail.** A context overflow, a timeout or an empty reply leaves the panel
  one-sided. Below 3 answered voices there is no synthesis.
- **Injected context reaches every voice.** Rule files, memory and hooks the harness loads
  into each subagent are the same for all five, and so are their biases. Name what your
  harness injects when it bears on the question.
- **Six subagents share one model's blind spots** when they all run on the same model. A
  different model for the skeptic or the critic widens the panel; nothing here measures
  how much.
- **The synthesizer writes the record** on Route A, so the record's reports are as honest
  as it is. On Route B you write them instead.
- **Nothing yet shows the council beats its baseline.** The check proves form. When you
  learn how the decision turned out, add a line `OUTCOME: <what happened>` to the record;
  only outcomes across many records can test the council's claim.
- **Caps are asked for, not enforced.** In the first measured run 4 of 6 agents went over
  their word cap with the cap in their task. In a later run on 26 open items, all 6 did:
  the input, not the voices, set the length. Set WORD_CAP for wide questions. The check
  catches a report over its cap; re-run the voice or ask for a shorter report.
- **Cost is six agent runs.** Keep REQUIRED_READS short; each voice caps its report.
