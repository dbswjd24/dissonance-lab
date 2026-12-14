# Dissonance Lab

**A computational model of sensory dissonance, tested against a classic consonance ranking.**

Live site: <https://dbswjd24.github.io/dissonance-lab/>  
Code: <https://github.com/dbswjd24/dissonance-lab>

Dissonance Lab implements the critical-band theory of sensory dissonance
(Plomp & Levelt 1965; Sethares 1993; Hutchinson & Knopoff 1978) as:

1. an **interactive website** for exploring dissonance curves, chords, and
   timbre, with a **proposed listening experiment** that saves ratings to CSV,
2. a **Python analysis pipeline** that tests the model's predictions against
   a historical consonance ranking (the median across seven studies reported
   by Malmberg 1918, as plotted by Schwartz et al. 2003, Fig. 6; the twelve
   values have not been checked against that figure, see
   `data/empirical/README.md`), and
3. a **simulated-listener analysis** that shows what the proposed experiment
   could detect. **No human participant data were collected or are reported.**

Built as a final project (software option) for a Music Perception &
Cognition course. It draws on Unit 4 (Consonance & Dissonance: critical
bandwidth, ERB, roughness, orchestration), Unit 6 (Timbre), Unit 2
(bottom-up vs. top-down processing), and Unit 5 (Pitch).

## Thesis

> A roughness model's ability to rank intervals depends on timbre: among the
> timbres tested, tones with full harmonic spectra produce it, and pure tones do not. And because roughness and
> harmonicity both follow the simple ratios of consonant intervals, a
> historical consonance ranking like Malmberg's (1918) cannot tell the two
> accounts apart.

Model predictions to test:

| Prediction | Where it is tested |
|---|---|
| Harmonic timbres produce consonance minima at simple ratios (2/1, 3/2, 4/3, 5/4, 5/3) | Curve tab, `fig1` |
| Pure (sine) tones have no consonance ordering beyond the critical band | Curve tab, `fig1`, `fig2` |
| Stretched timbres move the "octave" (consonance follows spectrum, Sethares 2005) | Curve tab, `fig1` |
| The same interval is rougher in a low register | Chords tab, `fig3` |
| Bright orchestration makes the same chord rougher (Schoenberg *Farben*, Unit 4) | Chords tab, `fig4` |
| Model rank order of dyads matches Malmberg's (1918) rank order | `fig2`, `correlations.csv` |
| Roughness and harmonicity make nearly the same ranking for harmonic tones | `results/simulation/fig6` |
| A musician vs. non-musician study could separate them, given enough listeners | `results/simulation/fig7`, `fig8` (simulated) |

## Run the analysis

```bash
pip install -r requirements.txt
python python/tests/test_model.py      # sanity checks
python python/tests/test_simulation.py
python python/analysis/validate.py     # writes results/
python python/analysis/simulate.py     # writes results/simulation/ (about 20 s)
python python/analysis/simulate.py --predictor-scale rank   # sensitivity check
```

If the proposed study is run later, put participants' CSV files (downloaded
from the website's *Listening study* tab) in `data/experiment/` and run
`validate.py` again. It adds a `listeners` dataset and `fig5_listener_data.png`.
`validate.py` skips any file produced by `simulate.py`, so simulated listeners
can never be analysed as real ones.

## Results so far (historical median ranking, C4 root)

From `results/summary.md` (Spearman ρ between predicted consonance and rank):

| Model | Timbre | ρ |
|---|---|---|
| Hutchinson-Knopoff (ERB) | mellow 1/k² | 0.95 |
| Hutchinson-Knopoff (critical band) | 6 harmonics | 0.90 |
| Tenney height (ratio-simplicity baseline) | n/a | 0.88 |
| Sethares | 6 harmonics | 0.76 |
| any model | sine tones | 0.36-0.37 (n.s.) |
| any model | stretched (2.1) | ≈ 0 |

Pure-tone models cannot explain the ranking. Harmonic-spectrum models can,
which supports Plomp & Levelt's claim that consonance between complex tones
comes from coinciding upper partials. A ratio-simplicity account fits about
as well, so the data alone cannot separate the roughness account from the
harmonicity account. Tenney height is a ratio-simplicity proxy for harmonicity,
not a model of hearing or of learned preference, and harmonicity preferences
may reflect both biological predispositions and musical experience.

## Simulated listeners (not real data)

`python/analysis/simulate.py` generates virtual listeners whose 1-7 ratings
are a weighted mix of the roughness model (H-K, ERB) and the harmonicity
model plus noise, using the website's study design. Simulated musicians
weight harmonicity 0.7, non-musicians 0.3; a null scenario uses 0.5 for both.
All settings are assumptions and can be changed on the command line.

| | Harmonic tones (site) | Pure tones |
|---|---|---|
| Agreement of the two models' rankings (Spearman ρ, no simulation) | 0.87 | 0.27 |
| Simulated power, 15 listeners per group | 0.77 | 0.87 |
| Simulated power, 20 listeners per group | 0.92 | 0.95 |
| False-positive rate under the null | ≈ 0.05 | ≈ 0.05 |

With the rank-based predictors (`--predictor-scale rank`) the harmonic-tone
results are almost the same (0.76 at 15 per group), and pure tones separate
the groups even more easily (0.99). The conclusion holds under both: with
harmonic tones the two accounts nearly coincide, so a study needs about 20
listeners per group, and pure-tone stimuli are the better test.

## Repository layout

```
index.html               website (tabs: curve, chords, experiment, about)
assets/
  model.js               roughness models + timbres (mirrors the Python)
  audio.js               Web Audio additive synthesis
  plot.js                small SVG charting helpers
  app.js                 UI + listening experiment
  style.css
python/
  dissonance/model.py    Sethares, Hutchinson-Knopoff (CB and ERB) models
  dissonance/timbres.py  spectra used everywhere
  analysis/validate.py   figures + correlations vs. empirical data
  analysis/simulate.py   simulated listeners, power analysis (no human data)
  tests/test_model.py    sanity checks against known results
  tests/test_simulation.py  checks for the simulation
data/
  empirical/intervals.csv  Malmberg (1918) ranks, just ratios
  experiment/              put listener CSVs from the website here
results/                 generated figures, correlations.csv, summary.md
results/simulation/      simulated-listener figures and summary (labelled SIMULATED)
docs/paper_outline.md    suggested structure for the 7-10 page paper
```

## References

See the *How it works* tab or `docs/paper_outline.md`.

## License

MIT
