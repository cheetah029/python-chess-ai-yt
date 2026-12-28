# Do the results depend on the answer sheets? (#658)

**Declared 2026-12-26, after the freeze of V2.3 and before any test or held-out result of the final runs was read.**

The reference sheets say which statements belong to which rule. They are the one item of the audit that was never varied
(`v23-value-audit.md`). They are an answer key, not a setting of the method, so there is no better value to look for, and
choosing between sheets by looking at scores would be wrong. What can be asked is whether a conclusion would survive
mistakes in the sheets.

**Where the sheets enter.** The removal check (`working_first`) uses the list of rules, the statements of each rule and a
reference removal per rule. The pair check, Experiment 1 and Experiment 2 use them too. Invariance and the count of
one-statement groups do not.

**What is run** (`tools/plan/v23run/sheet_robustness.py`), for V2.3 against each other version, on the test and on the
held-out games apart:

1. *Noise:* 5%, 10% and 20% of each game's labelled statements (at least one) move to another rule of the same sheet;
   1,000 draws.
2. *Leave one out:* each rule, and each game, left out once.

**What is counted:** rules won minus rules lost in the removal check, and right minus wrong pairs, ours minus theirs.

**How it is read, fixed here:** a comparison "does not depend on the sheets' details" if its sign is kept in at least 95%
of the draws at 10% and in every leave-one-out. Any other comparison is reported as depending on them. All three
shares are reported. This is a side result: the three-part verdict does not change, whatever comes out.

**The tool brought in line, 2026-12-28, still before any result was read.** Until then it left out rules only in the removal check, not in the
pair check, and the reading had to be worked out by hand. Now both checks leave out each rule and each game, the reading above is computed, a
margin of 0 is reported as "no difference" (there is no sign to keep), and a missing record stops the tool. The declaration above is unchanged. V2.3 is also compared
with round 12k, as everywhere since that day.

**What it does not cover.** The reference removals stay as written, so a wrongly described rule, or two rules that should be
one, is not tested. Random mistakes are not the same as a systematic view of what a rule is. The sheets were written by Claude and are
provisional; only people can check them (the human check, `human-check/README.md`).

**Check of the tool.** On the 18 development games with 12k's records, its margins equal those of the committed scores
(`runs/final_12k_verdict638`) for all six versions, in both checks.
