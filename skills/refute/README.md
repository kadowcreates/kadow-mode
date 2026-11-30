# refute

Tries to disprove a claim before an agent makes it: "done", "fixed", "tested", "no
regressions". A green suite proves only that nothing it checks went red. A test can pass
for a reason other than the one it claims, so this skill attacks the claim from three
sides.

1. The claim is written with its scope and the observation that would make it false.
   Evidence must cover the scope and keep three states: passed, failed, did not run.
2. Each test the claim rests on is made to fail on purpose, for its own reason. This is
   mutation testing with hand-written mutations.
3. A fresh agent that never saw the work tries to refute the claim from the evidence
   alone, and answers REFUTED, HOLDS or NO VERDICT.

**Script** (Python 3.10+, standard library): `mutate.py mutations.json` applies each
mutation to a copy of the project and runs the suite. It fails on a survivor with no reason,
a mutation whose text has moved, a crash scored as a catch, or a reason that cites a test
that does not exist. `mutate.py --self-test` checks the harness. `self-mutations.json` runs
the harness against its own rules: 10 mutations, 0 survived.
