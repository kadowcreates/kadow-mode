---
name: design-staircase
description: "Raise a product's design toward a professional reference look as a staircase the owner can walk: a design book as one self-contained HTML file that starts from the product exactly as it ships today, adds researched changes one step at a time, each with its reason, source and cost, each switchable, until the owner picks what to keep; then build the approved steps into the product and its design rules. Three modes: extend the live design (default), an alternate related direction beside it, or climb toward a reference site the owner likes. Use when the owner wants to see a design standard or UI in a page like a brand-standards site, asks for a '$10k', 'industry-leading' or 'professional' look, says 'stair-step the design', 'first principles redesign', or wants to compare design options before they ship."
---

# Design staircase

The owner judges a design by looking at it, so the work is a page they can walk, not a
report. Step 0 is the product exactly as it ships. Each later step adds a few changes and
says why. The owner can stop at any step, switch any change off, and say what to keep.
Nothing reaches the product until they say so.

**Never replace without being asked.** The owner liked something about the current design,
or it would not exist. Two redesigns that started from a blank page were rejected as "the
complete opposite of the goal"; the fix was a page that starts from the live stylesheet
with every change switchable. A different direction is shown only when the owner picks
a mode that asks for one (below), and always beside step 0, never instead of it.

## 0. Pick the mode

Ask once, with Extend as the recommendation, unless the request already names one:

| Mode | When | The stairs climb toward |
|---|---|---|
| **Extend** (default) | "Fix it", "make it professional", "expand on it" | The live design, kept and improved. |
| **Alternate** | "Show me something different", "what else could it be" | A tangentially related direction: it keeps the product's identity (name, mark, the idea the owner liked, the data it shows) and changes the visual language or layout. |
| **Reference** | The owner gives a site or app whose flow or look they like | That reference's structure and flow, mapped onto this product. |

- **Extend** follows the rest of this skill as written.
- **Alternate** builds the Extend staircase first, or at least step 0 and its strongest
  steps, then adds one alternate track beside it. Write down what the alternate keeps and
  what it changes. The owner compares the two tracks at matching steps and can take
  single changes across. Offer one alternate, two at most; more is a catalog, not a choice.
- **Reference** starts with a teardown of the reference: its page flow, navigation,
  information order, density, type scale, color roles and interaction patterns, each
  with a screenshot or quote. Say which parts fit this product and which don't, and why
  (different users, data or job). The stairs then climb from step 0 toward the parts
  that fit, so the result is related to the reference, not a copy. Take structure and
  flow, never the reference's brand, logo, copy, photos or exact palette. If the
  reference blocks automated reading, ask the owner for screenshots.
- The owner can switch modes mid-way. Keep the steps already built; a new mode adds a
  track, it does not erase one.

## 1. Read before you draw

- The live product's own styles, data and components. Build it from its repo in a scratch
  copy, never the owner's folder. If a base file is missing (gitignored, not deployed),
  say so on the page; don't invent its values silently.
- The house design standard and the product's design decisions (ADRs), in full.
- What the product measures or decides. A news site's data model, an engine's axes, a
  record system's states: the design must show what the system actually knows. One
  staircase was built on a left/right model the engine had already moved past; it was
  thrown away.
- Every screen and component: navigation, menus and fly-outs, lists, records, previews,
  cards, charts, KPI tiles, dialogs, settings, empty and error states. Write the
  inventory down. A screen you did not review is named on the page, not skipped quietly.

## 2. Build the book (first pass)

One page, in the style of a published brand-standards site.

**The book is a plain HTML file: HTML, CSS and JavaScript, self-contained, opened by
double-click in any browser.** No build step to view it, no CDN or network fetch, no
framework runtime, no tool tied to one model or provider. Fonts and images are inlined or
sit beside it. Any agent on any harness can make it, and the owner can open, share or host
it anywhere. If the harness can also publish pages, publishing a copy is optional; the
file stays the source.

- The real product running live inside it (its built output in an `iframe`, or its own
  stylesheet over representative markup), with a control to switch steps. Switches are
  plain JavaScript toggling classes or `data-` attributes on the root, so each change is
  one CSS block.
- Tokens (color, type, spacing, depth), components and the rules they follow.
- A short list of the weaknesses you see, each tied to a step that addresses it.
- Sample data that stresses the layout: long lists, late dates, long names, many apps.
  Shipped sample data hides problems. Label made-up data on the page. Where real data
  exists, add a "measured now" view beside the sample one.

Keep the book's editable source in a durable folder in the project, never only in a temp
or scratch folder: the roll-in (step 7) builds from it.

## 3. Climb in steps

Research how comparable platforms solve each problem (category leaders, design systems
such as Carbon, Fluent, Material, published studies). Then lay out steps:

| Step | Holds |
|---|---|
| 0 Today | The product as it ships. Nothing changed. |
| 1 … n | A few related changes each. Each states its reason, its source (link), and its cost (what it removes, hides or breaks). |

- Each change can be switched off on its own, and one control turns everything off
  ("Today") for comparison.
- Order steps from cheapest and least disputed (contrast fixes, spacing) to most
  ambitious (layout, identity). Any prefix of the stairs is a valid place to stop.
- A step that conflicts with a house rule shows the rule, the proposed wording and why.
  Do not change the rule; the owner decides.
- Ask the scale question for each structure: what happens at 10 times the apps, rows,
  outlets or text? A menu that works for 12 apps and drowns at 60 is not done. Give it a
  limit, and a different shape past the limit.

## 4. Answer questions as options, then build the chosen one

When the owner asks "would X be better?":

- Answer first, with a recommendation, the established pattern behind it (cite it), and
  its cost. A small table of where things go beats prose.
- Offer to build it into a named step. Build it there, not into a separate page.
- When the owner dislikes one element, swap it in place: add a control with the current
  version and two or three alternatives (for a chart: curve, dots, bar, blended curve,
  bell). Do not remove the direction around it.
- Do not swing to the opposite. "Too loud" means quieter, not stripped of color or
  removed. Change the one thing named and keep the rest.
- Where an option can be measured, measure it and say how strong the result is: a
  held-out comparison across the real data, a simulated false-positive rate for a label
  rule. "This is a lean, not proof" when the sample is small.

## 5. Check every pass by looking

After each change, render it and look, with whatever the harness has (browser automation,
a headless browser taking screenshots); if it has none, say so and ask the owner to look: light, dark, every theme the product ships (high
contrast, colorful), phone and wide, and the stress data. Look at the screens the change
did not target too; a fix in one place breaks the title row in another. Run the product's
tests on the copy; a failure caused by the stress data is explained, not ignored.

Report each pass with what changed, the departures (what you did more, less or
differently than asked), what you did not check, and the file's path. If you published a
copy and did not open it, say so.

## 6. Read the owner's approval narrowly

"That looks great" after a menu change approves the menu. "Good to roll in" after the
whole book approves the book. When unsure, ask one question that names the action and
its scope, with your recommendation. Approval covers the steps the owner has seen; a
change you add after it is a departure to report.

## 7. Roll in

- Build the approved steps into the product in its own branch, from the book's source.
  Remove the made-up sample data; keep the stress data only in tests.
- Each structural change gets a test that fails if it reverts (for example a menu count
  that must sit on its item, a list capped at five with a "show all").
- Tests that described the old layout are rewritten, and each rewrite is named. A test
  that fails for a real bug gets the fix, not a rewrite.
- Run the full suite, the browser tests and the accessibility checks; view the built
  product as the owner opens it.
- The rule changes go into the design standard in the same release, with the version bump,
  a changelog entry per rule with its reason, and the owner's words as the decision.
- Name every other product the rule changes bind and what each must change. Do not
  change them without the owner.
- Settings that the new design makes meaningless are removed, and saved user choices are
  kept where they still mean something.

## Done

The work stops when the owner has the change they asked for and nothing is left only in
the book: the approved steps are merged in the product and the standard, the steps not
taken are listed in the book as declined or open, and the final reply lists the
departures, the other products that must follow, and what was not checked.

## Don't

- Don't start from a blank page, or from your favorite system, when a live design exists.
  An Alternate or Reference track still starts at step 0.
- Don't clone a reference site. Its flow and structure inform the steps; its brand stays its own.
- Don't hand the owner a findings report where a page they can see would answer.
- Don't hide a cost: a feature hidden on phones, a count dropped, a setting removed.
- Don't pick colors before the structure is settled; color is the last step.
- Don't call a pass done from tests alone; layout bugs are found by looking.
