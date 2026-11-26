"""Tests for KibbleZurek-Lab. Every test grades a computed number
against a closed form or an independent implementation in main.py."""
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import main as kz

TOL = 1e-9


def test_mode_grid():
    ks = kz.mode_momenta(1024)
    assert len(ks) == 512
    assert abs(ks[0] - math.pi / 1024) < 1e-15
    assert all(0.0 < k < math.pi for k in ks)
    # symmetric zone: k and pi - k pair up
    assert abs(ks[0] + ks[-1] - math.pi) < 1e-12


def test_spinors_are_eigenvectors():
    for k in (0.3, 1.1, 2.4):
        for h in (0.0, 1.0, 2.0):
            a, b = kz.mode_ab(k, h)
            lam = kz.mode_lambda(k, h)
            gu, gv = kz.ground_spinor(k, h)
            eu, ev = kz.excited_spinor(k, h)
            assert abs(a * gu + b * gv + lam * gu) < 1e-12
            assert abs(b * gu - a * gv + lam * gv) < 1e-12
            assert abs(a * eu + b * ev - lam * eu) < 1e-12
            assert abs(gu.conjugate() * eu + gv.conjugate() * ev) < 1e-12


def test_gap_closed_forms():
    assert abs(kz.chain_gap(0.0) - 2.0) < TOL
    floor = 4.0 * math.sin(math.pi / (2 * kz.GRID_SITES))
    assert abs(kz.chain_gap(1.0) - floor) < 1e-12
    assert kz.chain_gap(1.0) < kz.chain_gap(0.4) < kz.chain_gap(2.0)


def test_lz_probability_form():
    # p = exp(-2 pi tau sin^2 k), computed from the formula's inputs
    for k, tau in ((0.5, 2.0), (1.0, 8.0), (0.25, 32.0)):
        expect = math.exp(-2.0 * math.pi * tau * math.sin(k) ** 2)
        assert abs(kz.lz_probability(k, tau) - expect) < 1e-15
    assert kz.lz_probability(1.0, 1e6) < 1e-100


def test_lz_vs_rk4_crossing_modes():
    rep = kz.modes_report()
    assert rep["max_abs_diff"] < 0.03
    for row in rep["rows"]:
        if row["crossing"]:
            assert row["abs_diff"] < 0.03


def test_noncrossing_mode_trap():
    rep = kz.modes_report()
    trap = [r for r in rep["rows"] if not r["crossing"]][0]
    assert trap["p_lz"] > 0.1            # the raw formula would count it
    assert trap["p_ode_rk4"] < 0.01      # integration leaves it unexcited
    assert kz.mode_crosses(0.5) is True
    assert kz.mode_crosses(3.05) is False


def test_sudden_limit():
    # instantaneous quench: RK4 at tiny tau_Q meets the angle formula
    p_ode = kz.ode_probability(1.0, 0.02, dt=0.0005)
    assert abs(p_ode - kz.sudden_probability(1.0)) < 0.02
    n = kz.defect_density_sudden()
    assert 0.35 < n < 0.45
    # sudden density exceeds the slowest LZ densities by a lot
    assert n > 10 * kz.defect_density_lz(256.0)


def test_ode_density_matches_lz_density():
    n_ode = kz.defect_density_ode(16.0)
    n_lz = kz.defect_density_lz(16.0, 128)
    assert abs(n_ode - n_lz) / n_lz < 0.05


def test_density_monotone_and_limits():
    rows = kz.sweep_rows()
    dens = [r["defect_density"] for r in rows]
    assert all(x > y for x, y in zip(dens, dens[1:]))
    assert kz.defect_density_lz(4096.0) < 0.006      # adiabatic limit
    ratio = kz.defect_density_lz(64.0) / kz.defect_density_lz(256.0)
    assert abs(ratio - 2.0) < 0.30                   # tau x4 -> n / 2


def test_scaling_fit():
    rep = kz.scaling_report()
    assert abs(rep["fitted_exponent"] - (-0.5)) < 0.06
    assert abs(rep["fitted_prefactor"] - rep["analytic_prefactor"]) \
        / rep["analytic_prefactor"] < 0.25
    assert abs(rep["analytic_prefactor"]
               - 1.0 / (2 * math.pi * math.sqrt(2))) < 1e-15
    assert rep["max_log_residual_frac_in_window"] < 0.05
    assert rep["fit_window_tau_q"] == [8.0, 512.0]


def test_freezeout_scaling():
    rep = kz.freezeout_report()
    assert abs(rep["fitted_exponent"] - 0.5) < 0.06
    t_hat = kz.freeze_out_time(64.0)
    assert abs(t_hat - math.sqrt(32.0)) / math.sqrt(32.0) < 0.25
    # t_hat / sqrt(tau_Q) stays near 1/sqrt(2) across the table
    for row in rep["rows"]:
        assert abs(row["t_hat_over_sqrt_tau"] - 1 / math.sqrt(2)) < 0.03


def test_quench_report():
    q = kz.quench_report(64.0)
    assert q["h_start"] == 2.0 and q["h_end"] == 0.0
    assert abs(q["gap_at_end"] - 2.0) < TOL
    assert abs(q["kink_spacing_lz"] * q["defect_density_lz"] - 1.0) < 1e-12
    assert 0.35 < q["defect_density_sudden_limit"] < 0.45


def test_classifier_scenarios():
    rep = kz.classifier_report()
    assert rep["fast_tau_0.25"]["label"] == "sudden-quench"
    assert rep["mid_tau_16"]["label"] == "kibble-zurek-scaling"
    assert rep["slow_tau_256"]["label"] == "kibble-zurek-scaling"
    assert rep["glacial_tau_4096"]["label"] == "adiabatic-limit"


def test_classifier_matches_policy_on_grid():
    for features, _ in kz.TRAINING_GRID:
        tau = 10.0 ** features[0]
        n = 10.0 ** features[1]
        assert kz.classify_regime(tau, n) == kz.policy_label(tau, n)


def test_hold_gates():
    assert len(kz.HOLD_GATES) == 14
    assert kz.gate("quantum_annealer_performance_claim") == "HOLD"
    assert kz.gate("defect_engineering_deployment") == "HOLD"
    assert kz.gate("run_simulation") == "PROCEED"


def test_seats_cannot_override():
    brains = kz.brains_report()
    assert brains["decider"]["can_override_hold"] is False
    assert brains["decider"]["model_id"] == "gemini-argon-4"
    assert len(brains["decider"]["trace_sha256_16"]) == 16
    assert brains["advisor"]["can_override_hold"] is False
    assert brains["flow"]["rendered"] is False
    assert brains["flow"]["live"] == 0


def test_run_checks_all_pass():
    checks = kz.run_checks()
    assert all(ok for _, ok in checks), [n for n, ok in checks if not ok]
    assert len(checks) >= 100


def test_hold_demo_exits_2():
    root = Path(__file__).resolve().parent.parent
    proc = subprocess.run([sys.executable, str(root / "main.py"),
                           "hold-demo"], capture_output=True, text=True)
    assert proc.returncode == 2
    assert "HOLD" in proc.stdout


def test_demo_deterministic():
    root = Path(__file__).resolve().parent.parent
    a = subprocess.run([sys.executable, str(root / "main.py"), "demo"],
                       capture_output=True, text=True)
    b = subprocess.run([sys.executable, str(root / "main.py"), "demo"],
                       capture_output=True, text=True)
    assert a.returncode == 0 and b.returncode == 0
    assert a.stdout == b.stdout
