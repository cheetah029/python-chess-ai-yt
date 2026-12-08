# Representation invariance: the baseline (step 3a, #526)

A development measurement for V2.3 (finish plan 2026-12-08, step 3a). It
changes no frozen result: Experiment 4's six rewrites are unchanged, and
their columns below reproduce the recorded consistency of every version
on the 7 frozen games (V1 0.9564, V2.0 0.9791, V2.1 0.9597, V2.2
0.9672).

**The rewrites.** Old six: scramble (scr), reorder (ord), extract (ext),
inline (inl), duplicate (dup), permute (perm). New five
(`rewrites.REPRESENTATION_REWRITES`), each verified exact:
- **A**, the successor-relation form: every transition as
  `after(F, ROLE, MOVE)`, with `next` bridged;
- **B**, a duplicated successor block: the rules as written plus an
  unused candidate-turn copy;
- **next-h** / **legal-h**: each `next` / `legal` rule's body moved into
  a helper;
- **perm-does**: the arguments of move-reading helpers reversed.

**The measure.** Consistency (Experiment 4): the BCubed F1 between the
grouping of the rewritten description, read back through the rewrite's
provenance, and the grouping of the original; the mean over 5 seeds
(seeded methods) and then over games. Run at a6e9de0, one game at a
time (`runs/inv3a_baseline_dev.json.gz`).

## The 8 development games

| version | scr | ord | ext | inl | dup | perm | A | B | next-h | legal-h | perm-does | old six | new five |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 1.000 | 0.979 | 0.940 | 0.884 | 0.902 | 1.000 | 0.771 | 0.874 | 0.861 | 0.879 | 1.000 | 0.9509 | 0.8769 |
| V2.0 | 0.997 | 0.998 | 0.975 | 0.970 | 0.926 | 1.000 | 0.897 | 0.910 | 0.933 | 0.971 | 1.000 | 0.9777 | 0.9421 |
| V2.1 | 1.000 | 0.991 | 0.920 | 0.902 | 0.883 | 1.000 | 0.832 | 0.864 | 0.870 | 0.906 | 1.000 | 0.9493 | 0.8944 |
| V2.2 | 1.000 | 0.999 | 0.941 | 0.948 | 0.896 | 1.000 | 0.833 | 0.915 | 0.929 | 0.929 | 1.000 | 0.9640 | 0.9213 |

## The 7 frozen development games

| version | scr | ord | ext | inl | dup | perm | A | B | next-h | legal-h | perm-does | old six | new five |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 1.000 | 0.985 | 0.954 | 0.889 | 0.911 | 1.000 | 0.793 | 0.887 | 0.877 | 0.890 | 1.000 | 0.9564 | 0.8893 |
| V2.0 | 0.997 | 1.000 | 0.980 | 0.971 | 0.927 | 1.000 | 0.902 | 0.916 | 0.936 | 0.972 | 1.000 | 0.9791 | 0.9452 |
| V2.1 | 1.000 | 1.000 | 0.947 | 0.914 | 0.897 | 1.000 | 0.861 | 0.881 | 0.894 | 0.927 | 1.000 | 0.9597 | 0.9127 |
| V2.2 | 1.000 | 1.000 | 0.950 | 0.956 | 0.898 | 1.000 | 0.851 | 0.924 | 0.939 | 0.933 | 1.000 | 0.9672 | 0.9292 |

## Homestead

| version | scr | ord | ext | inl | dup | perm | A | B | next-h | legal-h | perm-does | old six | new five |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 1.000 | 0.938 | 0.846 | 0.851 | 0.838 | 1.000 | 0.616 | 0.784 | 0.750 | 0.803 | 1.000 | 0.9122 | 0.7906 |
| V2.0 | 1.000 | 0.987 | 0.938 | 0.959 | 0.920 | 1.000 | 0.862 | 0.867 | 0.914 | 0.960 | 1.000 | 0.9674 | 0.9204 |
| V2.1 | 1.000 | 0.930 | 0.730 | 0.818 | 0.780 | 1.000 | 0.624 | 0.745 | 0.705 | 0.759 | 1.000 | 0.8762 | 0.7666 |
| V2.2 | 1.000 | 0.992 | 0.879 | 0.898 | 0.882 | 1.000 | 0.705 | 0.855 | 0.860 | 0.907 | 1.000 | 0.9419 | 0.8654 |

## Royal Chess (inspection only, never tuning)

Groups of each version on the original description and on forms A and B. The approximate alignment gives each rewritten statement the inspection page's category of the statement it came from (plumbing excluded); consistency is against the same version's grouping of the original (`runs/inv3a_royal_inspection.json`).

| version | form | groups | largest | one-statement | one-category | approximate alignment | consistency |
|---|---|---|---|---|---|---|---|
| V1 | original | 50 | 58 | 0 | 13 | 0.525 |  |
| V1 | A | 25 | 96 | 0 | 10 | 0.551 | 0.531 |
| V1 | B | 26 | 203 | 0 | 3 | 0.441 | 0.558 |
| V2.0 | original | 89 | 41 | 22 | 76 | 0.939 |  |
| V2.0 | A | 81 | 76 | 19 | 56 | 0.799 | 0.752 |
| V2.0 | B | 81 | 76 | 23 | 62 | 0.803 | 0.745 |
| V2.1 | original | 46 | 169 | 0 | 26 | 0.709 |  |
| V2.1 | A | 28 | 90 | 0 | 10 | 0.635 | 0.613 |
| V2.1 | B | 28 | 201 | 0 | 16 | 0.562 | 0.645 |
| V2.2 | original | 75 | 41 | 0 | 50 | 0.881 |  |
| V2.2 | A | 40 | 126 | 0 | 24 | 0.635 | 0.615 |
| V2.2 | B | 63 | 90 | 0 | 38 | 0.705 | 0.664 |
