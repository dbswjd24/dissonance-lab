# Paper outline (7-10 pages, software option)

Working title: **Sensation or learning? What a roughness model of consonance
can and cannot show**

Code: put the GitHub repository and the live site links directly under the
title (rubric requirement).

**Thesis.** A roughness model's ability to rank intervals depends on timbre:
harmonic tones produce it, and pure tones do not. And because roughness and
harmonicity both follow the simple ratios of consonant intervals, a historical
consonance ranking like Malmberg's (1918) cannot tell the two accounts apart.

**Say this early (introduction or methods).** The proposal planned a listening
study comparing musicians and non-musicians. No human data were collected.
The musician comparison is presented as simulated model predictions and as
future work.

## 1. Introduction (about 1 page)
- Bottom-up vs. top-down processing; consonance as a test case.
- Two accounts: sensory roughness (Plomp & Levelt, 1965) vs. learned
  harmonicity / ratio simplicity (McDermott, Lehr & Oxenham, 2010).
- Thesis. Marr's three levels as the frame for the paper.
- One sentence on what changed from the proposal (see above).

## 2. Background (1.5-2 pages)
- Basilar membrane, critical bandwidth and ERB (Zwicker & Terhardt, 1980;
  Glasberg & Moore, 1990).
- Roughness of pure tones (Plomp & Levelt, 1965) and its extension to complex
  tones by summing over partials (Kameoka & Kuriyagawa, 1969; Hutchinson &
  Knopoff, 1978; Sethares, 1993). Timbre dependence (Sethares, 2005).
- Evidence that preference follows harmonicity, not beating, and depends on
  training and culture (McDermott et al., 2010; Cousineau, McDermott & Peretz,
  2012; McDermott et al., 2016; Bowling, Purves & Gill, 2018).

## 3. Methods (about 2 pages)
- Model equations: Sethares; H-K with CB vs. ERB. Timbres (table of partials).
- Harmonicity baseline: Tenney height of the just ratio.
- Benchmark: Malmberg's (1918) ranking of the 12 dyads. State what tones his
  listeners heard (check the original).
- Analysis: Spearman rank correlation with permutation p-values.
- Simulated listeners (`simulate.py`): generative rule, weights (musicians 0.7,
  non-musicians 0.3, null 0.5), noise, study design copied from the website,
  harmonicity-advantage measure, permutation test, power over 5-30 per group.
  State clearly that these are simulations, and list the assumptions.

## 4. Results (about 2 pages)
- **4.1 Models vs. Malmberg** (Fig. 2, correlation table). H-K ERB ρ = .95,
  H-K CB .90, Tenney .88, Sethares .76.
- **4.2 Timbre dependence** (Fig. 1, sine-tone row of the table). Pure tones
  ρ ≈ .37 (n.s.); no minima beyond the critical band; stretched spectra move
  the minima (Sethares, 2005). Optional: register (Fig. 3), *Farben* (Fig. 4).
- **4.3 The two accounts nearly coincide** (simulation Fig. 6, no simulation
  needed). For harmonic tones the two models' rankings agree at ρ = .87; the
  tritone is the main point of disagreement. For pure tones ρ = .27.
- **4.4 Simulated study** (Figs. 7-8, labelled SIMULATED). With the site's
  harmonic tones, about 20 listeners per group give ~90% power; pure tones need
  fewer. The null scenario stays at ~5% false positives. Report the rank-based
  sensitivity check.

## 5. Discussion (1.5-2 pages)
- Marr: two different algorithms (critical-band interference vs. ratio
  simplicity) give nearly identical input-output behaviour, so behavioural
  rankings underdetermine the mechanism. Roughness models also make
  implementation-level claims (basilar membrane); Tenney height does not.
- Limits of purely bottom-up models: pure-tone collapse, yet listeners still
  hear pure-tone sevenths and tritones as dissonant.
- How the fit relates to McDermott et al. (2010) and Cousineau et al. (2012):
  they separated roughness from harmonicity with stimuli designed to decouple
  them; a ranking task like Malmberg's cannot.

## 6. Limitations and future work (about 1 page)
- Model limits: no masking or loudness weighting, no context or streaming.
- Malmberg: 1918 listeners, small sample, a smoothness/blending judgment.
- Proposed study: pleasantness ratings (not smoothness), musicians vs.
  non-musicians, about 20 per group, pure-tone and harmonic conditions.
  Simulation assumptions (weights, noise) are guesses until real data exist.

## 7. Conclusion (about 0.5 page)

## References (peer-reviewed core; check every entry against the original)

1. Plomp, R., & Levelt, W. J. M. (1965). Tonal consonance and critical bandwidth. *JASA, 38*, 548-560.
2. Sethares, W. A. (1993). Local consonance and the relationship between timbre and scale. *JASA, 94*, 1218-1228.
3. Hutchinson, W., & Knopoff, L. (1978). The acoustic component of Western consonance. *Interface, 7*, 1-29.
4. McDermott, J. H., Lehr, A. J., & Oxenham, A. J. (2010). Individual differences reveal the basis of consonance. *Current Biology, 20*(11), 1035-1041.
5. Cousineau, M., McDermott, J. H., & Peretz, I. (2012). The basis of musical consonance as revealed by congenital amusia. *PNAS, 109*(48), 19858-19863.
6. McDermott, J. H., Schultz, A. F., Undurraga, E. A., & Godoy, R. A. (2016). Indifference to dissonance in native Amazonians reveals cultural variation in music perception. *Nature, 535*, 547-550.
7. Bowling, D. L., Purves, D., & Gill, K. Z. (2018). Vocal similarity predicts the relative attraction of musical chords. *PNAS, 115*(1), 216-221.
8. Glasberg, B. R., & Moore, B. C. J. (1990). Derivation of auditory filter shapes from notched-noise data. *Hearing Research, 47*, 103-138.
9. Malmberg, C. F. (1918). The perception of consonance and dissonance. *Psychological Monographs, 25*, 93-133. (Benchmark; don't count toward the five.)

Other: Kameoka & Kuriyagawa 1969; Sethares 2005 (book); Terhardt 1974;
Zwicker & Terhardt 1980; Wright & Bregman 1987. Format everything in Chicago
author-date for the final paper.
