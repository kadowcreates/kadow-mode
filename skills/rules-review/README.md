# rules-review

Reviews the rules that govern an agent system from first principles: the rule files every
prompt loads, agent instructions, process and workflow docs, and the exceptions register.

1. **Purpose first:** state what the rules are for and the few things that must be true;
   every rule is graded against them.
2. **Measure:** each rule file's size and what loads it, since every line costs every prompt.
3. **Grade each unit:** which must-be-true it serves and against which incident, enforced or
   only written, checked at the dependent or only at the change, has it fired, cost. Verdict:
   keep, change, merge, promote, demote or cut, marked sure or unsure.
4. **Lenses:** first principles, then best practice (and say so when none exists); one home
   per rule; the code wins; a gate earns its place; contradiction is a finding.
5. **Ask, plan, apply:** unsure verdicts one at a time; the whole layer is reviewed before
   anything changes; dependents are checked before each edit.

Then run `memory-review`: memories that restate a rule become pointers. No scripts.
