# technical-writing

Writes and revises documentation and commit messages to two published standards, each
with one job. ASD-STE100 (Simplified Technical English) constrains the sentence. It
allows one instruction per sentence, 20 words for a procedure and 25 for a description,
and one word per meaning. The Google developer documentation style guide sets the
register: second person, present tense, sentence-case headings, no hedging words.

The goal is the shortest document that loses nothing. The skill names what is not fluff:
the failure behind a rule, a negative case, ids, paths and numbers. On any rewrite you diff
the load-bearing items before and after. A smaller character count is not evidence that
nothing was lost.

**Script** (Python 3.10+, standard library): `lint.py FILE...` or `lint.py -` for a commit
message on stdin. It reports sentence lengths against both ceilings and the banned and
weak words, ignoring code. `lint.py --self-test` checks the sentence splitter.
