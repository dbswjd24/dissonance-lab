"""Checks for the simulated-listener analysis (python/analysis/simulate.py).

Run:  python -m pytest python/tests   (or)   python python/tests/test_simulation.py
"""

import os
import shutil
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "analysis"))

import simulate as S  # noqa: E402
import validate as V  # noqa: E402


def test_ratings_are_on_the_website_scale():
    zR, zH = S.predictors("sawtooth")
    r, w = S.simulate_group(10, 0.5, zR, zH, S.Params(), np.random.default_rng(0))
    assert r.shape == (10, 2, 12)
    assert set(np.unique(r)) <= set(range(1, 8))
    assert ((w >= 0) & (w <= 1)).all()


def test_noise_free_listeners_recover_their_model():
    # A listener who uses only harmonicity should correlate better with H than with R.
    zR, zH = S.predictors("sawtooth")
    p = S.Params(noise=1e-9, w_sd=0.0, scale=1.0)
    rng = np.random.default_rng(1)
    h, _ = S.simulate_group(5, 1.0, zR, zH, p, rng)
    r, _ = S.simulate_group(5, 0.0, zR, zH, p, rng)
    assert (S.advantage(h, zR, zH) > 0).all()
    assert (S.advantage(r, zR, zH) < 0).all()


def test_hypothesis_beats_null_and_null_is_calibrated():
    zR, zH = S.predictors("sawtooth")
    p, rng = S.Params(), np.random.default_rng(2)
    hyp = [S.run_experiment(20, "hypothesis", zR, zH, p, rng, 200)[2] for _ in range(60)]
    nul = [S.run_experiment(20, "null", zR, zH, p, rng, 200)[2] for _ in range(60)]
    assert np.mean(hyp) > 0.05
    assert abs(np.mean(nul)) < 0.02


def test_sine_tones_decouple_the_two_models():
    # Plomp & Levelt (1965): beyond the critical band pure tones are not rough,
    # so roughness and ratio simplicity agree much less than for harmonic tones.
    rho = lambda t: S.spearman_rows(*(lambda a, b: (a[None, :], b))(*S.predictors(t)))[0]
    assert rho("sawtooth") > 0.8
    assert rho("sine") < 0.5


def test_validate_refuses_simulated_files():
    tmp = tempfile.mkdtemp()
    try:
        old_root = V.ROOT
        os.makedirs(os.path.join(tmp, "data", "experiment"))
        zR, zH = S.predictors("sawtooth")
        rng = np.random.default_rng(3)
        groups = {g: S.simulate_group(3, 0.5, zR, zH, S.Params(), rng) for g in ("musician", "non-musician")}
        S.write_example_csv(os.path.join(tmp, "data", "experiment", "sim.csv"), groups, "sawtooth", S.Params(), rng)
        V.ROOT = tmp
        data, n = V.load_listener_data(S.NAMES)
        assert data is None and n == 0
    finally:
        V.ROOT = old_root
        shutil.rmtree(tmp)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)
