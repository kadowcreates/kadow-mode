---
name: project-charter
description: "Turn a project idea into a ready-to-paste project charter: name, slug, one-sentence purpose, a Vision (what it is, who it is for, what success looks like) and 4 to 7 Core Promises that each carry a test. Use for /project-charter, when the owner names a new project or product, is filling in a project creation form, asks 'what vision', 'what promises' or 'what rules' for a project, or an existing project's charter is still placeholders. It writes the charter only; it does not create the repo or build the project."
---

# Project charter

The owner has an idea and a creation form to fill in. Give them text they can paste, in one
reply, before any building starts.

## 1. Read before writing

- **The owner's own words.** Collect every requirement they stated, with the exact phrase.
  These outrank anything you infer.
- **What exists.** Search the project list and the idea and work records for the same thing.
  If one covers it, say so and stop: the owner chooses between extending it and starting new.
- **The form and the house rules.** If the creation form, its template or its check is
  readable, use its field names, limits and order. Read two existing charters for style, and
  any promises every project inherits. Do not repeat an inherited promise.

## 2. Settle what the words leave open

Look for a word with two meanings that lead to different projects ("online" can be a private
repo, a public repo or a website). If the reading changes the Vision, ask that one question,
with your recommendation. Otherwise choose, and list the choice under Assumptions.

## 3. Write it

| Field | Rule |
|---|---|
| Name | Plain words that say what it is. Use the industry term if one exists |
| Slug | Lowercase letters, digits and hyphens; starts with a letter or digit |
| Purpose | One sentence |
| Form choices | One line for each other field on the form, such as where it lives or who owns it. Leave the owner's own choices to them |
| Vision | One to three short paragraphs: what it is, who it is for, what success looks like |
| Core Promises | 4 to 7, one per line, each ending in `Test:` and how to check it |

**Vision.** Success is something a stranger could observe: a person finishes a task, a number
is reached. "High quality" and "easy to use" are not observable.

**Core Promises** are the rules the project must never break. Each one:

- is a rule, not a feature or a task. "Add search" belongs on the roadmap;
- can be broken. If you cannot describe the project breaking it, cut it;
- names its test on the same line: a command, a check or something a person can look at;
- comes from the owner's words, or from a harm this kind of project can do, such as losing
  data, leaking private data, spending money or showing a wrong number. Never pad to reach 7.

## 4. Check it

1. Every requirement from step 1 appears in the Vision or in a promise. Name any that does not.
2. Every promise has a `Test:` and sits on one line, because forms split promises by line.
3. If work already exists, list each promise it breaks today.
4. No secrets, private addresses or confidential details: a charter is often the first file
   other people read.

## 5. Reply

Give each field in its own copy block, in the form's order. Then, in a few lines: assumptions,
promises broken today, and what the owner does next. Stop there. Creating the project and
building it are separate steps, and the owner starts the first one.

If the owner corrects the text, return the whole corrected field, not a patch.
