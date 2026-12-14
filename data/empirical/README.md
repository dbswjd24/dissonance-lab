# Empirical reference data

`intervals.csv` lists the 12 chromatic dyads with

- `just_p`, `just_q`: the just-intonation ratio commonly used to name each
  interval (used for the Tenney-height "simple ratio" baseline).
- `malmberg_rank`: a consonance rank for each dyad (1 = most consonant),
  intended to be the median ranking across the seven psychophysical studies
  reported by Malmberg (1918), as plotted in Schwartz, Howe & Purves (2003),
  Figure 6.

## Provenance and limitations of `malmberg_rank`

- The twelve values first appear in the project's initial commit (ada9c4a,
  4 November 2026). The repository contains no record of how they were
  obtained from the source.
- They have **not** been checked value by value against the plotted medians in
  Schwartz et al. (2003), Figure 6. Exact correspondence to the published
  medians is therefore unconfirmed.
- Partial consistency only: the text of Schwartz et al. (2003) identifies the
  major second, major seventh and minor second as the least consonant
  intervals, which matches this file's ranks 10, 11 and 12.
- The column is a strict ordering 1-12 with no ties. If the published medians
  contain ties, this file does not preserve them.
- An earlier version of this note said the ranks are also reproduced in
  Sethares (2005); that was not verified and has been removed.
- Every correlation, p-value and figure in `results/` is computed against these
  values as they stand. They have not been changed, and they should be read
  with this limitation in mind.

Sources:

- Malmberg, C. F. (1918). The perception of consonance and dissonance.
  *Psychological Monographs, 25*(2), 93-133.
- Schwartz, D. A., Howe, C. Q., & Purves, D. (2003). The statistical structure
  of human speech sounds predicts musical universals. *Journal of
  Neuroscience, 23*(18), 7160-7168.

## Adding more datasets

Any CSV with columns `interval` (m2 ... P8) and a numeric column can be
compared with the models. For example, mean pleasantness ratings from
McDermott, Lehr & Oxenham (2010) or Bowling, Purves & Gill (2018) can be added
as new columns; `analysis/validate.py` correlates every numeric column whose
name ends in `_rank` (lower = more consonant) or `_rating` (higher = more
consonant).
