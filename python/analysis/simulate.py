"""Simulated listeners: what the listening study *would* show under each hypothesis.

NO HUMAN DATA ARE USED OR PRODUCED HERE. Every rating this script writes comes
from a generative model of a listener, and every output is labelled SIMULATED.
Simulated files are written to ``results/simulation/`` and are refused by
``validate.py`` if they are ever copied into ``data/experiment/``.

Why simulate?
-------------
The proposal predicted that non-musicians' consonance ratings would track
sensory roughness and musicians' ratings would track a learned, ratio-simplicity
(harmonicity) model. No listener data were collected, so this script asks three
questions that can be answered with the models alone:

1. **Can the study design tell the two accounts apart at all?** Across the 12
   dyads, roughness (Hutchinson-Knopoff, ERB) and Tenney height make very
   similar predictions for harmonic tones. If two models predict nearly the
   same thing, ratings cannot discriminate between them (a Marr-style
   point: different algorithms, near-identical input-output behaviour).
2. **How many participants would the study need?** Power of a musician vs.
   non-musician comparison at several group sizes.
3. **Which stimuli would separate the accounts better?** With pure (sine)
   tones, roughness predictions collapse beyond the critical band (Plomp &
   Levelt, 1965) while ratio simplicity does not, so the two predictors
   decouple.

Generative listener model (assumptions, all adjustable on the command line)
----------------------------------------------------------------------------
For listener j and dyad i:

    latent_ij = w_j * zH_i + (1 - w_j) * zR_i
    rating    = clip(round(4 + SCALE * latent_ij + noise), 1, 7),  noise ~ N(0, NOISE)

zR = z-scored predicted consonance from roughness (-roughness),
zH = z-scored predicted consonance from harmonicity (-Tenney height).
w_j ~ N(mu_group, W_SD), clipped to [0, 1], is the listener's reliance on
harmonicity. This mirrors the website study: 12 equal-tempered dyads, a
1-7 harsh-to-smooth scale, 2 repetitions, roots drawn from A3-F4.

Scenarios: ``hypothesis`` (musicians mu = 0.7, non-musicians mu = 0.3) and
``null`` (both groups mu = 0.5).

Per listener we compute the *harmonicity advantage*
    A_j = rho(ratings_j, zH) - rho(ratings_j, zR)
and compare groups with a two-sided permutation test.

Usage (from the repository root):

    python python/analysis/simulate.py            # full run, ~1 min
    python python/analysis/simulate.py --quick    # fewer experiments
    python python/analysis/simulate.py --predictor-scale rank   # sensitivity check

Outputs (results/simulation/, or results/simulation/rank_predictors/):

  fig6_model_overlap.png         the two models' predictions plotted against each other
  fig7_simulated_studies.png     spread of group differences over many simulated studies
  fig8_power.png                 power vs. listeners per group
  simulated_ratings_EXAMPLE.csv  one simulated study in the website's CSV format
  simulation_summary.md          all numbers, with settings
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
from dataclasses import dataclass, field

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from dissonance import TIMBRES, dyad_roughness, note_to_hz, tenney_height  # noqa: E402

OUT = os.path.join(ROOT, "results", "simulation")
SIM_BANNER = "SIMULATED DATA - not human participants"

# Dyads in the same order as data/empirical/intervals.csv and the website.
DYADS = [
    ("m2", 1, 16, 15), ("M2", 2, 9, 8), ("m3", 3, 6, 5), ("M3", 4, 5, 4),
    ("P4", 5, 4, 3), ("TT", 6, 45, 32), ("P5", 7, 3, 2), ("m6", 8, 8, 5),
    ("M6", 9, 5, 3), ("m7", 10, 16, 9), ("M7", 11, 15, 8), ("P8", 12, 2, 1),
]
NAMES = [d[0] for d in DYADS]
ROOT_RANGE = ("A3", "F4")  # the website draws each trial's root from this range


@dataclass
class Params:
    model: str = "hk_erb"
    scale: float = 1.2      # rating units per 1 SD of latent consonance
    noise: float = 1.0      # SD of trial-to-trial rating noise (rating units)
    w_sd: float = 0.15      # between-listener SD of the harmonicity weight
    reps: int = 2           # repetitions per dyad (website default)
    predictor_scale: str = "z"  # "z": model magnitudes; "rank": model orderings only
    mu: dict = field(default_factory=lambda: {
        "hypothesis": {"musician": 0.7, "non-musician": 0.3},
        "null": {"musician": 0.5, "non-musician": 0.5},
    })


# --------------------------------------------------------------------------- predictors
def zscore(x):
    x = np.asarray(x, dtype=float)
    return (x - x.mean()) / x.std()


def predictors(timbre: str, model: str = "hk_erb", n_roots: int = 9, scale: str = "z"):
    """z-scored roughness and harmonicity predictions for the 12 dyads.

    Roughness is averaged over roots spread across the website's A3-F4 range,
    because each study trial uses a random root in that range.
    """
    lo, hi = (note_to_hz(n) for n in ROOT_RANGE)
    roots = np.geomspace(lo, hi, n_roots)
    rough = np.array([
        np.mean([dyad_roughness(f0, 2 ** (s / 12), TIMBRES[timbre], model) for f0 in roots])
        for _, s, _, _ in DYADS
    ])
    tenney = np.array([tenney_height(p, q) for _, _, p, q in DYADS])
    if scale == "rank":  # each model predicts only an ordering of the dyads
        return zscore(rank_rows(-rough)), zscore(rank_rows(-tenney))
    return zscore(-rough), zscore(-tenney)


# --------------------------------------------------------------------------- stats
def rank_rows(x):
    """Average ranks along the last axis (ties share the mean rank)."""
    x = np.asarray(x, dtype=float)
    out = np.empty_like(x)
    for idx in np.ndindex(x.shape[:-1]):
        row = x[idx]
        order = np.argsort(row, kind="mergesort")
        r = np.empty(len(row))
        r[order] = np.arange(1, len(row) + 1)
        for v in np.unique(row):
            m = row == v
            r[m] = r[m].mean()
        out[idx] = r
    return out


def spearman_rows(Y, x):
    """Spearman rho between each row of Y and the vector x (nan if a row is flat)."""
    ry, rx = rank_rows(Y), rank_rows(x)
    ry = ry - ry.mean(axis=-1, keepdims=True)
    rx = rx - rx.mean()
    den = np.sqrt((ry ** 2).sum(axis=-1) * (rx ** 2).sum())
    with np.errstate(invalid="ignore", divide="ignore"):
        return (ry @ rx) / den


def perm_test(a, b, rng, n_perm=2000):
    """Two-sided permutation test on the difference of group means."""
    a, b = a[~np.isnan(a)], b[~np.isnan(b)]
    pooled = np.concatenate([a, b])
    obs = a.mean() - b.mean()
    idx = np.argsort(rng.random((n_perm, len(pooled))), axis=1)
    perm = pooled[idx]
    diffs = perm[:, : len(a)].mean(axis=1) - perm[:, len(a):].mean(axis=1)
    return obs, (np.sum(np.abs(diffs) >= abs(obs) - 1e-12) + 1) / (n_perm + 1)


# --------------------------------------------------------------------------- simulation
def simulate_group(n, mu, zR, zH, p: Params, rng):
    """Ratings array (n listeners, reps, 12 dyads) and each listener's weight."""
    w = np.clip(rng.normal(mu, p.w_sd, n), 0, 1)
    latent = w[:, None] * zH[None, :] + (1 - w[:, None]) * zR[None, :]
    noisy = 4 + p.scale * latent[:, None, :] + rng.normal(0, p.noise, (n, p.reps, len(zR)))
    return np.clip(np.rint(noisy), 1, 7), w


def advantage(ratings, zR, zH):
    """Per-listener harmonicity advantage rho(H) - rho(R), from mean ratings."""
    m = ratings.mean(axis=1)
    return spearman_rows(m, zH) - spearman_rows(m, zR)


def run_experiment(n_per_group, scenario, zR, zH, p: Params, rng, n_perm=2000):
    mus = p.mu[scenario]
    rm, _ = simulate_group(n_per_group, mus["musician"], zR, zH, p, rng)
    rn, _ = simulate_group(n_per_group, mus["non-musician"], zR, zH, p, rng)
    am, an = advantage(rm, zR, zH), advantage(rn, zR, zH)
    diff, pval = perm_test(am, an, rng, n_perm)
    return am, an, diff, pval


def power_curve(ns, scenario, zR, zH, p: Params, rng, n_exp, n_perm, alpha=0.05):
    out = []
    for n in ns:
        hits = sum(run_experiment(n, scenario, zR, zH, p, rng, n_perm)[3] < alpha for _ in range(n_exp))
        out.append(hits / n_exp)
    return np.array(out)


# --------------------------------------------------------------------------- outputs
def write_example_csv(path, groups, timbre, p: Params, rng):
    """One simulated study, in the website's CSV format plus a `simulated` column."""
    lo, hi = (note_to_hz(n) for n in ROOT_RANGE)
    head = ["simulated", "participant", "group", "harmonicity_weight", "timbre", "rep", "interval",
            "semitones", "root_hz", "rating"]
    with open(path, "w", newline="") as fh:
        fh.write(f"# {SIM_BANNER}. Generated by python/analysis/simulate.py. Do not analyse as real data.\n")
        w = csv.writer(fh)
        w.writerow(head)
        for g, (ratings, weights) in groups.items():
            for j in range(ratings.shape[0]):
                pid = f"SIM-{'MUS' if g == 'musician' else 'NON'}-{j + 1:02d}"
                for r in range(ratings.shape[1]):
                    for i, (name, semis, _, _) in enumerate(DYADS):
                        w.writerow([1, pid, g, f"{weights[j]:.3f}", timbre, r + 1, name, semis,
                                    f"{np.exp(rng.uniform(np.log(lo), np.log(hi))):.2f}",
                                    int(ratings[j, r, i])])


def fig_predictors(path, preds):
    fig, axes = plt.subplots(1, len(preds), figsize=(5.2 * len(preds), 4.4))
    for ax, (label, (zR, zH)) in zip(np.atleast_1d(axes), preds.items()):
        r = np.corrcoef(zR, zH)[0, 1]
        rho = spearman_rows(zR[None, :], zH)[0]
        ax.scatter(zR, zH, color="C0")
        for x, y, n in zip(zR, zH, NAMES):
            ax.annotate(n, (x, y), textcoords="offset points", xytext=(4, 3), fontsize=8)
        ax.set_title(f"{label}\nPearson r = {r:.2f}, Spearman rho = {rho:.2f}", fontsize=9)
        ax.set_xlabel("roughness model: predicted consonance (z)")
        ax.set_ylabel("harmonicity model (-Tenney height, z)")
    fig.suptitle("Model predictions only (no listener data): how similar are the two accounts?", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_distributions(path, dists, n):
    """Group difference in harmonicity advantage across many simulated studies."""
    fig, axes = plt.subplots(1, len(dists), figsize=(5.2 * len(dists), 4.2), sharey=True)
    for ax, (stim, by_scen) in zip(np.atleast_1d(axes), dists.items()):
        allv = np.concatenate([d for d, _ in by_scen.values()])
        bins = np.linspace(allv.min(), allv.max(), 30)
        for scen, color in (("null", "0.55"), ("hypothesis", "C0")):
            d, pv = by_scen[scen]
            ax.hist(d, bins=bins, alpha=0.6, color=color,
                    label=f"{scen}: mean {d.mean():.2f}, {np.mean(pv < .05):.0%} of studies p < .05")
        ax.axvline(0, color="k", lw=0.8, ls=":")
        ax.set_title(stim, fontsize=9)
        ax.set_xlabel("musicians minus non-musicians\n(harmonicity advantage, rho(H) - rho(R))")
        ax.legend(fontsize=7.5, loc="upper left")
    np.atleast_1d(axes)[0].set_ylabel("number of simulated studies")
    fig.suptitle(f"{SIM_BANNER}: results of many simulated studies, {n} listeners per group",
                 fontsize=10, color="firebrick")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_power(path, ns, curves):
    fig, ax = plt.subplots(figsize=(7, 4.4))
    styles = {"hypothesis": "-", "null": ":"}
    for (stim, scen), pw in curves.items():
        ax.plot(ns, pw, styles[scen], marker="o", color="C0" if stim.startswith("harmonic") else "C3",
                label=f"{stim}, {scen}")
    ax.axhline(0.8, color="0.6", lw=0.8, ls="--")
    ax.axhline(0.05, color="0.6", lw=0.8, ls="--")
    ax.text(ns[-1], 0.81, "80% power", ha="right", va="bottom", fontsize=8, color="0.4")
    ax.text(ns[-1], 0.06, "alpha = .05", ha="right", va="bottom", fontsize=8, color="0.4")
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("listeners per group")
    ax.set_ylabel("proportion of simulated studies with p < .05")
    ax.set_title(f"{SIM_BANNER}\nPower to detect a musician vs. non-musician difference", fontsize=9, color="firebrick")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# --------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="fewer simulated experiments (for testing)")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--n-example", type=int, default=15, help="listeners per group in the example study")
    ap.add_argument("--noise", type=float, default=Params.noise)
    ap.add_argument("--scale", type=float, default=Params.scale)
    ap.add_argument("--w-sd", type=float, default=Params.w_sd)
    ap.add_argument("--predictor-scale", choices=["z", "rank"], default="z",
                    help="z: listeners weight the models' predicted magnitudes; rank: only their orderings")
    args = ap.parse_args(argv)

    p = Params(noise=args.noise, scale=args.scale, w_sd=args.w_sd, predictor_scale=args.predictor_scale)
    rng = np.random.default_rng(args.seed)
    n_exp, n_perm = (60, 300) if args.quick else (400, 1000)
    ns = [5, 10, 15, 20, 30]
    out = OUT if p.predictor_scale == "z" else os.path.join(OUT, "rank_predictors")
    os.makedirs(out, exist_ok=True)

    stimuli = {"harmonic tones (sawtooth, as on the site)": "sawtooth", "pure tones (sine)": "sine"}
    preds = {lab: predictors(t, p.model, scale=p.predictor_scale) for lab, t in stimuli.items()}
    fig_predictors(os.path.join(out, "fig6_model_overlap.png"), preds)

    # example dataset in the website's CSV format (hypothesis scenario, harmonic tones)
    zR, zH = preds["harmonic tones (sawtooth, as on the site)"]
    csv_groups = {g: simulate_group(args.n_example, p.mu["hypothesis"][g], zR, zH, p, rng)
                  for g in ("musician", "non-musician")}
    write_example_csv(os.path.join(out, "simulated_ratings_EXAMPLE.csv"), csv_groups, "sawtooth", p, rng)

    # spread of results across many simulated studies at the example group size
    dists = {}
    for lab, (r_, h_) in preds.items():
        dists[lab] = {}
        for scen in ("hypothesis", "null"):
            runs = [run_experiment(args.n_example, scen, r_, h_, p, rng, n_perm)[2:] for _ in range(n_exp)]
            dists[lab][scen] = (np.array([d for d, _ in runs]), np.array([q for _, q in runs]))
    fig_distributions(os.path.join(out, "fig7_simulated_studies.png"), dists, args.n_example)

    # power, both stimulus sets, both scenarios
    curves = {}
    for lab, (r_, h_) in preds.items():
        short = "harmonic tones" if lab.startswith("harmonic") else "pure tones"
        for scen in ("hypothesis", "null"):
            curves[(short, scen)] = power_curve(ns, scen, r_, h_, p, rng, n_exp, n_perm)
    fig_power(os.path.join(out, "fig8_power.png"), ns, curves)

    # summary
    L = ["# Simulated listeners - summary", "", f"**{SIM_BANNER}.** Every number below comes from model",
         "listeners generated by `python/analysis/simulate.py`. None of it describes real people.", "",
         "## Settings", "",
         f"- roughness model: `{p.model}` averaged over roots {ROOT_RANGE[0]}-{ROOT_RANGE[1]}; harmonicity: -Tenney height",
         f"- rating = clip(round(4 + {p.scale} * latent + N(0, {p.noise})), 1, 7); {p.reps} repetitions per dyad",
         f"- harmonicity weight w ~ N(mu, {p.w_sd}) clipped to [0, 1]",
         f"- predictors: {'z-scored model values (magnitudes)' if p.predictor_scale == 'z' else 'z-scored ranks (orderings only)'}",
         "- hypothesis scenario: musicians mu = 0.7, non-musicians mu = 0.3; null scenario: both 0.5",
         f"- power: {n_exp} simulated studies per point, {n_perm}-permutation test, alpha = .05",
         f"- random seed {args.seed}", "",
         "## 1. How similar are the two models' predictions? (no simulation involved)", "",
         "| stimuli | Pearson r (zR, zH) | Spearman rho |", "|---|---|---|"]
    for lab, (r_, h_) in preds.items():
        L.append(f"| {lab} | {np.corrcoef(r_, h_)[0, 1]:.2f} | {spearman_rows(r_[None, :], h_)[0]:.2f} |")
    L += ["", f"## 2. Many simulated studies, {args.n_example} listeners per group", "",
          "Group difference = mean harmonicity advantage of musicians minus non-musicians.", "",
          "| stimuli | scenario | mean difference | SD across studies | studies with p < .05 |",
          "|---|---|---|---|---|"]
    for lab, by_scen in dists.items():
        for scen, (d, pv) in by_scen.items():
            L.append(f"| {lab} | {scen} | {d.mean():.3f} | {d.std():.3f} | {np.mean(pv < .05):.0%} |")
    L += ["", "## 3. Power (proportion of simulated studies with p < .05)", "",
          "| stimuli | scenario | " + " | ".join(f"n={n}" for n in ns) + " |",
          "|---|---|" + "---|" * len(ns)]
    for (stim, scen), pw in curves.items():
        L.append(f"| {stim} | {scen} | " + " | ".join(f"{v:.2f}" for v in pw) + " |")
    L += ["", "Under the null scenario these proportions should stay near .05 (false-positive rate).", ""]
    with open(os.path.join(out, "simulation_summary.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
