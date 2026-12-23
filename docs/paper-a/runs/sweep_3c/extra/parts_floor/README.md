# How many subjects before a helper is split: 2, 3 and 4 (#645, #648, 2026-12-23)

A helper relation whose every rule names exactly one subject is split by subject when it names at least
2 different ones (`v2.subject_parts`). Measured at 3 and 4, on top of subject slot value 4, under the
adoption rule of `../slot_floor/README.md`.

- **Where it can matter: 1 of the 324 development inputs**, breakthrough case_split, where a helper names
  2 subjects (`census.json`). So 3 and 4 give the same groups; the rule takes the smaller, 3.
- **Rewording, 5 seeds:** that cell goes from 0.8691 to 0.8708 at every seed (+0.0017): 1 better, 0 worse.
- **No original reaches it, so there is no removal evidence either way,** and no one-statement group changes.
- **Order effects:** 0 of 515 cases (12 hand-built games, three of them with a helper naming exactly 2, 3
  and 4 subjects; 10 random games; breakthrough case_split).
- **Royal Chess, seed 0:** unchanged (main session's run).

It passes the rule as fixed in advance. The evidence is one input and a gain of 0.0017.
