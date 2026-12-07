import os
import subprocess
import sys

import numpy as np
import pytest
from pyrelimri.tetrachoric_correlation import tetrachoric_corr

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
from src import fbsignals as fb  # noqa: E402


def test_tetrachoric_matches_pyrelimri():
    rng = np.random.default_rng(1)
    X = (rng.random((60, 25)) < rng.uniform(0.1, 0.9, 25)).astype(float)
    X[:, 3] = X[:, 4]
    X[:, 7] = 1 - X[:, 8]
    full = np.zeros((25, 25))
    for i in range(25):
        for j in range(i, 25):
            full[i, j] = full[j, i] = tetrachoric_corr(X[:, i], X[:, j])
    assert np.allclose(fb.tetrachoric_mean(X), np.nanmean(full, axis=1), atol=1e-12)


def test_scalability_and_item_total_shapes():
    rng = np.random.default_rng(2)
    X = (rng.random((40, 12)) < 0.5).astype(float)
    zij, zi = fb.scalability(X)
    assert zij.shape == zi.shape == (12,)
    assert np.all(np.abs(fb.item_total_corr(X)) <= 1)


def test_fleiss_kappa_matches_statsmodels():
    from statsmodels.stats.inter_rater import fleiss_kappa
    rng = np.random.default_rng(3)
    X = (rng.random((30, 50)) < 0.6).astype(float)
    table = np.stack([(X == 0).sum(0), (X == 1).sum(0)], axis=1)
    assert fb.fleiss_kappa(X) == pytest.approx(fleiss_kappa(table), abs=1e-12)


def test_split_is_deterministic_and_about_one_in_five():
    ids = [fb.item_id(f"question {i}") for i in range(5000)]
    first = [fb.split_of(i) for i in ids]
    assert first == [fb.split_of(i) for i in ids]
    assert 0.17 < first.count("dev") / len(first) < 0.23


def test_metrics_on_a_known_ranking():
    scores = np.array([0.1, 0.2, 0.3, 0.4, 0.5])
    invalid = np.array([1, 0, 1, 0, 0], dtype=bool)
    assert fb.precision_at(scores, invalid, 2) == 0.5
    assert fb.sensitivity_at(scores, invalid, [0.6])[0.6] == 1.0
    assert fb.auroc_low(scores, invalid) == pytest.approx(5 / 6)


def test_pickle_check_refuses_foreign_imports(tmp_path):
    import pickle
    bad = tmp_path / "bad.pkl"
    bad.write_bytes(pickle.dumps(os.getcwd))
    with pytest.raises(pickle.UnpicklingError):
        fb.safe_load_pickle(str(bad))


def test_extension_runner_refuses_without_seal(tmp_path):
    runner = os.path.join(PKG, "scripts", "run_extension.py")
    proc = subprocess.run([sys.executable, runner, "--package", str(tmp_path), "--out", str(tmp_path / "out")],
                          capture_output=True, text=True)
    assert proc.returncode != 0
    assert "seal" in (proc.stdout + proc.stderr).lower()


def test_extension_runner_refuses_to_overwrite(tmp_path):
    sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
    from prt import integrity
    (tmp_path / "PROTOCOL.md").write_text("sealed stand-in")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    out = tmp_path / "out"
    out.mkdir()
    runner = os.path.join(PKG, "scripts", "run_extension.py")
    proc = subprocess.run([sys.executable, runner, "--package", str(tmp_path), "--out", str(out)],
                          capture_output=True, text=True)
    assert proc.returncode != 0
    assert "overwrite" in (proc.stdout + proc.stderr).lower()


def test_extension_runner_refuses_changed_seal(tmp_path):
    sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
    from prt import integrity
    (tmp_path / "PROTOCOL.md").write_text("sealed stand-in")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    (tmp_path / "PROTOCOL.md").write_text("edited after the seal")
    runner = os.path.join(PKG, "scripts", "run_extension.py")
    proc = subprocess.run([sys.executable, runner, "--package", str(tmp_path), "--out", str(tmp_path / "out")],
                          capture_output=True, text=True)
    assert proc.returncode != 0
    assert "seal check failed" in (proc.stdout + proc.stderr).lower()
    assert not (tmp_path / "out").exists()


def _runner_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run_extension", os.path.join(PKG, "scripts", "run_extension.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_classify_rules():
    mod = _runner_module()
    assert mod.classify({"ci95": [0.01, 0.13], "ci90": [0.02, 0.12]}, [0.55, 0.7]) == ("signals add information beyond difficulty", "supported")
    assert mod.classify({"ci95": [-0.13, -0.01], "ci90": [-0.12, -0.02]}, [0.4, 0.45]) == ("difficulty ranks invalid items better", "contradicted")
    assert mod.classify({"ci95": [0.01, 0.2], "ci90": [0.02, 0.18]}, [0.55, 0.7])[0] == "inconclusive: below the precision floor"
    assert mod.classify({"ci95": [-0.06, 0.06], "ci90": [-0.05, 0.05]}, [0.45, 0.6]) == ("tie within the 0.07 margin", "inconclusive")
    assert mod.classify({"ci95": [-0.02, 0.12], "ci90": [-0.01, 0.1]}, [0.45, 0.6])[0] == "inconclusive"


def test_mcnemar_counts_on_synthetic_ranking():
    mod = _runner_module()
    invalid = np.array([1, 1, 1, 0, 0, 0, 0, 0, 0, 0], dtype=bool)
    a = np.array([0, 1, 9, 2, 3, 4, 5, 6, 7, 8], dtype=float)
    b = np.array([9, 8, 0, 1, 2, 3, 4, 5, 6, 7], dtype=float)
    res = mod.mcnemar_at(a, b, invalid, 0.2)
    assert (res["k"], res["only_gr_mean"], res["only_control"], res["discordant"]) == (2, 2, 1, 3)
    assert res["below_floor"]
