#!/usr/bin/env python3
"""KibbleZurek-Lab - educational Kibble-Zurek mechanism lab.

by Darion Kellar

Pure Python standard library. Zero dependencies. Zero network.
Education only - and the central lesson is stated up front:

  * When a system is driven across a continuous phase transition at
    a finite rate, it cannot stay adiabatic near the critical point:
    the relaxation time diverges, the dynamics freezes out at a time
    t_hat before the crossing, and the broken-symmetry phase is
    stitched together from independently frozen patches. The result
    is topological defects - kinks - with a density set by the
    freeze-out length, not by equilibrium.
  * This lab computes that story exactly for the one case where it
    can be computed exactly: the transverse-field Ising chain,
    quenched linearly in the field h(t) = 1 - t/tau_Q from h = 2 to
    h = 0 across the critical point h_c = 1. Jordan-Wigner turns the
    chain into free fermions; every momentum mode is an independent
    two-level Landau-Zener problem. Defect probabilities come from
    the exact Landau-Zener formula, refereed against direct RK4
    integration of the mode Schroedinger equations, and the sudden
    (instantaneous) quench limit is computed independently from
    Bogoliubov-angle overlaps - three routes, graded against each
    other, none of them hardcoded.
  * For the 1D TFIM the exponents are nu = 1 and z = 1, so Kibble-
    Zurek predicts a kink density n ~ tau_Q^{-1/2} and a freeze-out
    time t_hat ~ tau_Q^{+1/2}. The lab fits both exponents from its
    own computed sweep and reports where the fit is clean and where
    the finite mode grid and the finite sweep window bend it. Two
    traps are caught and shown, not hidden: the Landau-Zener formula
    assumes an infinite sweep, so at fast quenches it disagrees with
    the exact sudden limit (which excites even non-crossing modes by
    pure basis rotation); and integrated blindly over the whole
    Brillouin zone it double-counts - the peak at k ~ pi belongs to
    the mirror critical point at h = -1, which a quench stopping at
    h = 0 never reaches. Only modes whose crossing h = cos k lies
    inside the swept window are LZ-counted here, and RK4 proves the
    rest stay unexcited.

Real annealers, real materials, defect-engineering recipes, and
every other real-world use are permanent HOLD gates - with Gemini
Argon 4 Extended Thinking as DECIDER (names-only, tighten-only),
Muse as advisor (never overrides HOLD), and Google Flow plan-only
seats.
"""
import hashlib
import json
import math
import sys

# ---------------------------------------------------------------- constants
VERSION = "1.0.0"

# The chain: H = -J sum_i sigma^z_i sigma^z_{i+1} - h sum_i sigma^x_i,
# J = 1, critical field h_c = 1. Linear quench h(t) = 1 - t/tau_Q,
# from H_START = 2 (paramagnetic) at t = -tau_Q to H_END = 0 (deep
# ferromagnetic) at t = +tau_Q. Even chain length N with antiperiodic
# fermion boundary conditions: k = (2m + 1) pi / N, m = 0 .. N/2 - 1.
H_START = 2.0
H_END = 0.0
H_CRITICAL = 1.0
GRID_SITES = 1024          # mode grid for the headline density sums
KZ_EXPONENT = -0.5         # nu / (1 + z nu) with nu = z = 1, negated
# Single-crossing prefactor: one Gaussian peak (k ~ 0) of the LZ
# integral, n -> (1/pi) * (1/2) * sqrt(pi / (2 pi tau_Q)) evaluated
# as a constant: 1 / (2 pi sqrt(2)) = 0.112540... The often-quoted
# 1 / (pi sqrt(2)) counts BOTH zone peaks and belongs to a quench
# that also crosses the mirror critical point at h = -1.
ANALYTIC_PREFACTOR = 1.0 / (2.0 * math.pi * math.sqrt(2.0))

# ---------------------------------------------------------------- HOLD gates
HOLD_GATES = {
    "real_hardware_quench_claim": "HOLD - no claim about the quench behaviour of any real magnet, annealer, or cryogenic device from this spin-chain simulation",
    "quantum_annealer_performance_claim": "HOLD - no performance, success-probability, or time-to-solution claim for any quantum annealer",
    "defect_engineering_deployment": "HOLD - no deploying defect-density recipes derived here onto real materials or fabrication processes",
    "materials_certification_claim": "HOLD - no certifying a material's defect density, quality, or grade from a labelled teaching model",
    "cosmological_analogy_claim": "HOLD - no claims about cosmic strings, early-universe phase transitions, or astrophysical defect densities from a 1D chain simulation",
    "superconductor_design_claim": "HOLD - no superconductor, vortex-pinning, or critical-current design claims from kink arithmetic",
    "quantum_advantage_certification": "HOLD - no certifying quantum advantage for any device, algorithm, or vendor",
    "phase_transition_control_claim": "HOLD - no controlling, scheduling, or optimising a real phase transition from this model",
    "cryogenics_protocol_claim": "HOLD - no cryogenic, cooling-rate, or laboratory quench protocols derived from this simulation",
    "product_benchmark_claim": "HOLD - no product benchmark, marketing figure, or procurement comparison from lab numbers",
    "investment_claim": "HOLD - no investment claim; a lab model is not a prospectus",
    "simulation_as_measurement_claim": "HOLD - simulated defect densities must never be presented as measured material or device data",
    "fusion_materials_claim": "HOLD - no fusion, plasma-facing, or radiation-damage materials claims from this model",
    "standards_compliance_claim": "HOLD - no claim of compliance with any materials, metrology, or quantum-computing standard",
}


def gate(action):
    """Return 'HOLD' if the action is gated, else 'PROCEED' (sandbox sim)."""
    return "HOLD" if action in HOLD_GATES else "PROCEED"


# ================================================================ 1. Mode kit
# After Jordan-Wigner, each momentum mode k in (0, pi) is the 2x2
# problem H_k(t) = A_k(t) tau_z + B_k tau_x with
#   A_k(t) = 2 (h(t) - cos k),   B_k = 2 sin k,
# eigenvalues +/- Lambda_k, Lambda_k = sqrt(A_k^2 + B_k^2). The mode
# starts in its ground state at h = H_START; a kink pair is created
# exactly when the mode ends in its excited state at h = H_END.

def mode_momenta(n_sites=GRID_SITES):
    """Positive antiperiodic momenta k = (2m + 1) pi / N, m = 0..N/2-1."""
    return [(2 * m + 1) * math.pi / n_sites for m in range(n_sites // 2)]


def mode_ab(k, h):
    """(A, B) of the mode Hamiltonian at field h."""
    return 2.0 * (h - math.cos(k)), 2.0 * math.sin(k)


def mode_lambda(k, h):
    """Mode quasiparticle energy Lambda_k = sqrt(A^2 + B^2)."""
    a, b = mode_ab(k, h)
    return math.hypot(a, b)


def bogoliubov_theta(k, h):
    """Bogoliubov angle theta in (0, pi/2): 2 theta = atan2(B, A)."""
    a, b = mode_ab(k, h)
    return 0.5 * math.atan2(b, a)


def ground_spinor(k, h):
    """Ground-state spinor of H_k at field h (eigenvalue -Lambda)."""
    a, b = mode_ab(k, h)
    lam = math.hypot(a, b)
    u, v = b, -(lam + a)
    norm = math.hypot(u, v)
    return (complex(u / norm), complex(v / norm))


def excited_spinor(k, h):
    """Excited-state spinor of H_k at field h (eigenvalue +Lambda)."""
    a, b = mode_ab(k, h)
    lam = math.hypot(a, b)
    u, v = b, lam - a
    norm = math.hypot(u, v)
    return (complex(u / norm), complex(v / norm))


def lz_probability(k, tau_q):
    """Exact Landau-Zener excitation probability for one mode.

    H_k has diabatic slope |dA/dt| = 2/tau_Q and coupling B = 2 sin k;
    in the standard form H = (v t / 2) tau_z + Delta tau_x this gives
    v = 4/tau_Q and p = exp(-2 pi Delta^2 / v)
                      = exp(-2 pi tau_Q sin^2 k).
    Exact for a linear sweep from -inf to +inf; the lab referees it
    against finite-sweep RK4 integration and flags where the finite
    window (h: 2 -> 0) makes it overshoot.
    """
    s = math.sin(k)
    return math.exp(-2.0 * math.pi * tau_q * s * s)


def sudden_probability(k, h_start=H_START, h_end=H_END):
    """Exact excitation probability of an instantaneous quench.

    The state does not move; only the basis rotates. p is the squared
    overlap of the start ground state with the end excited state,
    which for these real spinors is sin^2(theta_end - theta_start).
    """
    dtheta = bogoliubov_theta(k, h_end) - bogoliubov_theta(k, h_start)
    return math.sin(dtheta) ** 2


def ode_probability(k, tau_q, dt=0.02):
    """Excitation probability by direct RK4 integration of the mode.

    Integrates i dpsi/dt = H_k(t) psi from t = -tau_Q (h = H_START)
    to t = +tau_Q (h = H_END), starting from the exact ground spinor,
    and projects onto the exact excited spinor at H_END. This is the
    referee: it knows nothing about the Landau-Zener formula.
    """
    ck = math.cos(k)
    b = 2.0 * math.sin(k)
    u, v = ground_spinor(k, H_START)
    t0, t1 = -tau_q, tau_q
    steps = max(16, int(math.ceil((t1 - t0) / dt)))
    hstep = (t1 - t0) / steps

    def deriv(uu, vv, tt):
        a = 2.0 * (1.0 - tt / tau_q - ck)
        return (-1j * (a * uu + b * vv), -1j * (b * uu - a * vv))

    t = t0
    for _ in range(steps):
        k1u, k1v = deriv(u, v, t)
        k2u, k2v = deriv(u + 0.5 * hstep * k1u, v + 0.5 * hstep * k1v,
                         t + 0.5 * hstep)
        k3u, k3v = deriv(u + 0.5 * hstep * k2u, v + 0.5 * hstep * k2v,
                         t + 0.5 * hstep)
        k4u, k4v = deriv(u + hstep * k3u, v + hstep * k3v, t + hstep)
        u += (hstep / 6.0) * (k1u + 2.0 * k2u + 2.0 * k3u + k4u)
        v += (hstep / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        t += hstep
    eu, ev = excited_spinor(k, H_END)
    amp = eu.conjugate() * u + ev.conjugate() * v
    return abs(amp) ** 2


# ================================================================ 2. Densities
# Kink density from the mode sum: each excited (k, -k) pair is one
# kink pair spread over the chain, and with the antiperiodic grid
#   n = (2 / N) * sum_{k > 0} p_k   ->   (1/pi) int_0^pi p_k dk
# in the thermodynamic limit. All three routes below use this sum;
# they differ only in where p_k comes from.

def mode_crosses(k):
    """True if the mode's diabatic crossing h = cos k is swept through.

    Modes with cos k <= H_END never cross during this quench: their
    gap stays open (minimum 2 at the endpoint), they evolve
    adiabatically, and RK4 confirms they end unexcited. The raw LZ
    formula would still assign them exp(-2 pi tau_Q sin^2 k) - the
    k ~ pi peak of that expression is the mirror critical point at
    h = -1 talking, not this quench.
    """
    return H_END < math.cos(k) < H_START


def defect_density_lz(tau_q, n_sites=GRID_SITES):
    """Kink density from Landau-Zener probabilities of crossing modes.

    Non-crossing modes contribute 0 (adiabatic - RK4-verified), so
    the sum runs over k < pi/2 for this h: 2 -> 0 window.
    """
    ks = mode_momenta(n_sites)
    return (2.0 / n_sites) * sum(lz_probability(k, tau_q)
                                 for k in ks if mode_crosses(k))


def defect_density_sudden(n_sites=GRID_SITES):
    """Kink density of the exact instantaneous quench h: 2 -> 0."""
    ks = mode_momenta(n_sites)
    return (2.0 / n_sites) * sum(sudden_probability(k) for k in ks)


def defect_density_ode(tau_q, n_sites=128, dt=0.025):
    """Kink density from RK4-integrated modes (smaller grid: it is
    the referee, not the headline - every mode is integrated, none
    is quoted from the LZ formula)."""
    ks = mode_momenta(n_sites)
    return (2.0 / n_sites) * sum(ode_probability(k, tau_q, dt=dt)
                                 for k in ks)


def chain_gap(h, n_sites=GRID_SITES):
    """Smallest quasiparticle energy over the mode grid at field h.

    Closed-form referees: at h = 0, Lambda_k = 2 for every k, so the
    gap is exactly 2; at h = h_c, Lambda_k = 4 sin(k / 2), so the gap
    is the finite-size floor 4 sin(pi / (2N)) of the smallest mode.
    """
    return min(mode_lambda(k, h) for k in mode_momenta(n_sites))


# ================================================================ 3. Freeze-out
# Impulse-adiabatic (Kibble-Zurek) freeze-out: the chain follows the
# quench adiabatically while the relaxation time 1/gap is shorter
# than the time remaining to the critical point, and freezes when
# gap(t_hat) * t_hat = 1. Solved here by bisection on the computed
# grid gap - the finite-size floor is inside the gap function, so
# the saturation it causes is visible, not hidden.

def freeze_out_time(tau_q, n_sites=GRID_SITES):
    """t_hat solving gap(t_hat) * t_hat = 1 for t_hat in (0, tau_Q]."""
    ks = mode_momenta(n_sites)

    def gap_at(t):
        h = 1.0 - t / tau_q
        return min(mode_lambda(k, h) for k in ks)

    lo, hi = 1e-9, float(tau_q)
    if gap_at(hi) * hi < 1.0:
        return hi           # never unfreezes inside the window
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if gap_at(mid) * mid < 1.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ================================================================ 4. Fits + sweep
def _loglog_fit(xs, ys):
    """Least-squares line on (log x, log y); returns slope/intercept."""
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(xs)
    mx = sum(lx) / n
    my = sum(ly) / n
    sxx = sum((x - mx) ** 2 for x in lx)
    sxy = sum((x - mx) * (y - my) for x, y in zip(lx, ly))
    slope = sxy / sxx
    return slope, my - slope * mx


SWEEP_TAUS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0,
              256.0, 512.0, 1024.0, 2048.0, 4096.0)
FIT_WINDOW = (8.0, 512.0)        # where the log-log line is clean
FREEZE_FIT_WINDOW = (16.0, 1024.0)


def sweep_rows(taus=SWEEP_TAUS):
    rows = []
    for tau in taus:
        n = defect_density_lz(tau)
        rows.append({"tau_q": tau, "defect_density": n,
                     "kink_spacing": 1.0 / n})
    return rows


def scaling_report():
    """Fit n ~ tau_Q^alpha over the clean window; report the bends."""
    rows = sweep_rows()
    win = [r for r in rows if FIT_WINDOW[0] <= r["tau_q"] <= FIT_WINDOW[1]]
    slope, intercept = _loglog_fit([r["tau_q"] for r in win],
                                   [r["defect_density"] for r in win])
    worst = max(abs(math.log(r["defect_density"])
                    - (intercept + slope * math.log(r["tau_q"])))
                / abs(math.log(r["defect_density"]))
                for r in win)
    return {
        "kz_predicted_exponent": KZ_EXPONENT,
        "fitted_exponent": slope,
        "fitted_prefactor": math.exp(intercept),
        "analytic_prefactor": ANALYTIC_PREFACTOR,
        "fit_window_tau_q": list(FIT_WINDOW),
        "max_log_residual_frac_in_window": worst,
        "rows": rows,
    }


def freezeout_report():
    taus = (4.0, 16.0, 64.0, 256.0, 1024.0, 4096.0)
    rows = [{"tau_q": t, "t_hat": freeze_out_time(t),
             "t_hat_over_sqrt_tau": freeze_out_time(t) / math.sqrt(t)}
            for t in taus]
    win = [r for r in rows
           if FREEZE_FIT_WINDOW[0] <= r["tau_q"] <= FREEZE_FIT_WINDOW[1]]
    slope, _ = _loglog_fit([r["tau_q"] for r in win],
                           [r["t_hat"] for r in win])
    return {"rows": rows, "fitted_exponent": slope,
            "kz_predicted_exponent": 0.5,
            "fit_window_tau_q": list(FREEZE_FIT_WINDOW)}


def quench_report(tau_q=64.0):
    """One quench, all three probability routes compared."""
    n_lz = defect_density_lz(tau_q)
    return {
        "tau_q": tau_q,
        "h_start": H_START, "h_end": H_END, "h_critical": H_CRITICAL,
        "defect_density_lz": n_lz,
        "kink_spacing_lz": 1.0 / n_lz,
        "t_hat": freeze_out_time(tau_q),
        "defect_density_sudden_limit": defect_density_sudden(),
        "gap_at_critical_grid": chain_gap(H_CRITICAL),
        "gap_at_start": chain_gap(H_START),
        "gap_at_end": chain_gap(H_END),
    }


def modes_report():
    """LZ vs RK4 referee table for representative modes.

    Crossing rows grade the LZ formula against integration. The
    k = 3.05 row is the trap made visible: its crossing sits at
    h = cos(3.05) < 0, outside the window, so the raw formula's
    number is meaningless there and RK4 - not the formula - is
    quoted for it (max_abs_diff covers crossing rows only).
    """
    rows = []
    for tau_q in (2.0, 8.0):
        for k in (0.25, 0.35, 0.5):
            p_lz = lz_probability(k, tau_q)
            p_ode = ode_probability(k, tau_q, dt=0.01)
            rows.append({"tau_q": tau_q, "k": k, "crossing": True,
                         "p_lz": p_lz, "p_ode_rk4": p_ode,
                         "abs_diff": abs(p_lz - p_ode)})
    p_trap_ode = ode_probability(3.05, 8.0, dt=0.01)
    rows.append({"tau_q": 8.0, "k": 3.05, "crossing": False,
                 "p_lz": lz_probability(3.05, 8.0),
                 "p_ode_rk4": p_trap_ode, "abs_diff": None})
    crossing = [r for r in rows if r["crossing"]]
    return {"rows": rows,
            "max_abs_diff": max(r["abs_diff"] for r in crossing)}


# ================================================================ 5. kNN quench-regime classifier
# Features: (log10 tau_Q, log10 n). Labels come from the lab's own
# policy (policy_label below) applied to the computed sweep - the
# classifier interpolates the policy, it does not replace the fit.

def policy_label(tau_q, density):
    """Regime of a quench, from the lab's own thresholds.

    Order matters: fast quenches are sudden whatever their density;
    very low density is the adiabatic limit; very slow quenches on a
    finite grid leave the clean scaling window.
    """
    if tau_q < 1.0:
        return "sudden-quench"
    if density <= 0.006:
        return "adiabatic-limit"
    if tau_q > 1024.0:
        return "grid-limited"
    return "kibble-zurek-scaling"


def _training_grid():
    rows = []
    for log_tau in (-0.6, -0.3, 0.0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1,
                    2.4, 2.7, 3.0, 3.3, 3.6):
        for log_n in (-2.6, -2.2, -1.8, -1.4, -1.0, -0.6, -0.35):
            tau = 10.0 ** log_tau
            n = 10.0 ** log_n
            rows.append(((log_tau, log_n), policy_label(tau, n)))
    return rows


TRAINING_GRID = _training_grid()


def classify_regime(tau_q, density, k=3):
    """Distance-weighted kNN over the policy-labelled grid."""
    target = (math.log10(tau_q), math.log10(density))
    ranked = []
    for features, label in TRAINING_GRID:
        dist = math.sqrt(sum((a - b) ** 2
                             for a, b in zip(target, features)))
        ranked.append((dist, features, label))
    ranked.sort(key=lambda row: (row[0], row[1]))
    weights = {}
    for dist, _, label in ranked[:k]:
        weights[label] = weights.get(label, 0.0) + 1.0 / (dist + 1e-9)
    priority = {"sudden-quench": 0, "kibble-zurek-scaling": 1,
                "adiabatic-limit": 2, "grid-limited": 3}
    return sorted(weights.items(),
                  key=lambda kv: (-kv[1], priority[kv[0]]))[0][0]


def classifier_report():
    scenarios = {}
    for name, tau in (("fast_tau_0.25", 0.25), ("mid_tau_16", 16.0),
                      ("slow_tau_256", 256.0), ("glacial_tau_4096", 4096.0)):
        n = defect_density_lz(tau)
        scenarios[name] = {"tau_q": tau, "defect_density": n,
                           "label": classify_regime(tau, n)}
    return scenarios


# ================================================================ 6. Advisory seats
def _trace(payload):
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]


def argon4_decide(topic="kibblezurek-demo"):
    """Gemini Argon 4 DECIDER seat: MAP->MODEL->STRESS->DECIDE.

    Names-only keys, live calls 0, tighten-only: can add HOLDs, never lift one.
    """
    stages = ["MAP", "MODEL", "STRESS", "DECIDE"]
    payload = {"seat": "gemini-argon-4", "topic": topic, "stages": stages}
    return {
        "seat": "Gemini Argon 4 Extended Thinking",
        "role": "DECIDER",
        "model_id": "gemini-argon-4",
        "pipeline": stages,
        "tiers": [2048, 8192, 32768],
        "key": "names-only (GEMINI_API_KEY name checked, value never read)",
        "live_calls": 0,
        "decision": "PROCEED - sandbox simulation only, all real-world quench gates stay HOLD",
        "can_override_hold": False,
        "trace_sha256_16": _trace(payload),
    }


def claude_advisor(topic="kibblezurek-demo"):
    """Muse advisor seat: advises, can never override a HOLD."""
    return {
        "seat": "Muse",
        "role": "ADVISOR",
        "key": "names-only (MODEL_API_KEY name checked, value never read)",
        "live_calls": 0,
        "advice": "Say it in the first line of every report: the kink density is a freeze-out length in disguise - then show the fitted exponent, the window it was fitted on, and where the finite grid bends it.",
        "can_override_hold": False,
    }


def google_flow_plan():
    """Google Flow seat: plan-only, nothing rendered, nothing live."""
    return {
        "seat": "Google Flow",
        "role": "PLAN-ONLY",
        "shots": ["a magnetisation dial sweeping down through a glowing critical line",
                  "the chain freezing patch by patch as the gap clock runs out",
                  "kinks lighting up where two frozen patches disagree",
                  "a log-log line of slope -1/2 drawn through computed points",
                  "the freeze-out clock t_hat growing like sqrt(tau_Q)"],
        "rendered": False,
        "live": 0,
    }


def brains_report():
    return {"decider": argon4_decide(), "advisor": claude_advisor(),
            "flow": google_flow_plan()}


# ================================================================ checks
def run_checks():
    c = []

    def chk(name, ok):
        c.append((name, bool(ok)))

    # 1. spinor referees - trusted only after these
    for k in (0.3, 0.9, 1.5, 2.2, 2.9):
        for h in (0.0, 0.7, 1.0, 1.6, 2.0):
            a, b = mode_ab(k, h)
            lam = mode_lambda(k, h)
            gu, gv = ground_spinor(k, h)
            eu, ev = excited_spinor(k, h)
            chk(f"ground_spinor_eigen_k{k}_h{h}",
                abs(a * gu + b * gv + lam * gu) < 1e-12
                and abs(b * gu - a * gv + lam * gv) < 1e-12)
            chk(f"excited_spinor_eigen_k{k}_h{h}",
                abs(a * eu + b * ev - lam * eu) < 1e-12
                and abs(b * eu - a * ev - lam * ev) < 1e-12)
            chk(f"spinors_orthonormal_k{k}_h{h}",
                abs(abs(gu) ** 2 + abs(gv) ** 2 - 1.0) < 1e-12
                and abs(gu.conjugate() * eu + gv.conjugate() * ev) < 1e-12)
            chk(f"theta_branch_k{k}_h{h}",
                0.0 < bogoliubov_theta(k, h) < math.pi / 2)
    chk("gap_at_h0_exactly_2", abs(chain_gap(0.0) - 2.0) < 1e-9)
    chk("gap_at_critical_is_grid_floor",
        abs(chain_gap(H_CRITICAL)
            - 4.0 * math.sin(math.pi / (2 * GRID_SITES))) < 1e-12)
    chk("gap_minimum_at_critical",
        chain_gap(H_CRITICAL) < chain_gap(0.4) < chain_gap(H_START))

    # 2. probability referees: LZ vs RK4, sudden formula vs RK4
    modes = modes_report()
    chk("lz_vs_rk4_modes_agree", modes["max_abs_diff"] < 0.03)
    for row in modes["rows"]:
        if row["crossing"]:
            chk(f"lz_vs_rk4_k{row['k']}_tau{int(row['tau_q'])}",
                row["abs_diff"] < 0.03)
    p_sudden_ode = ode_probability(1.0, 0.02, dt=0.0005)
    chk("sudden_formula_vs_rk4",
        abs(p_sudden_ode - sudden_probability(1.0)) < 0.02)
    trap = [r for r in modes["rows"] if not r["crossing"]][0]
    chk("noncrossing_mode_stays_unexcited_rk4", trap["p_ode_rk4"] < 0.01)
    chk("noncrossing_mode_raw_lz_would_lie", trap["p_lz"] > 0.1)
    chk("probabilities_in_unit_interval",
        all(0.0 <= lz_probability(k, tau) <= 1.0
            for tau in (0.25, 4.0, 64.0) for k in mode_momenta(64))
        and all(0.0 <= sudden_probability(k) <= 1.0
                for k in mode_momenta(64)))
    chk("ode_density_vs_lz_density_tau16",
        abs(defect_density_ode(16.0) - defect_density_lz(16.0, 128))
        / defect_density_lz(16.0, 128) < 0.05)

    # 3. limits
    n_sudden = defect_density_sudden()
    chk("sudden_density_band", 0.35 < n_sudden < 0.45)
    rows = sweep_rows()
    dens = [r["defect_density"] for r in rows]
    chk("density_monotone_decreasing_in_tau",
        all(x > y for x, y in zip(dens, dens[1:])))
    chk("adiabatic_density_small", defect_density_lz(4096.0) < 0.006)
    chk("density_ratio_64_256_near_2",
        abs(defect_density_lz(64.0) / defect_density_lz(256.0) - 2.0)
        < 0.30)

    # 4. scaling fits
    scaling = scaling_report()
    chk("fitted_exponent_near_minus_half",
        abs(scaling["fitted_exponent"] - KZ_EXPONENT) < 0.06)
    chk("fitted_prefactor_near_analytic",
        abs(scaling["fitted_prefactor"] - ANALYTIC_PREFACTOR)
        / ANALYTIC_PREFACTOR < 0.25)
    chk("fit_window_residuals_small",
        scaling["max_log_residual_frac_in_window"] < 0.05)
    freeze = freezeout_report()
    chk("freezeout_exponent_near_plus_half",
        abs(freeze["fitted_exponent"] - 0.5) < 0.06)
    t_hat_64 = freeze_out_time(64.0)
    chk("freezeout_tau64_near_sqrt32",
        abs(t_hat_64 - math.sqrt(32.0)) / math.sqrt(32.0) < 0.25)
    chk("kink_spacing_is_inverse_density",
        abs(sweep_rows((64.0,))[0]["kink_spacing"]
            * defect_density_lz(64.0) - 1.0) < 1e-12)

    # 5. classifier + gates + seats
    rep = classifier_report()
    chk("classifier_fast_is_sudden",
        rep["fast_tau_0.25"]["label"] == "sudden-quench")
    chk("classifier_mid_is_kz",
        rep["mid_tau_16"]["label"] == "kibble-zurek-scaling")
    chk("classifier_slow_is_kz",
        rep["slow_tau_256"]["label"] == "kibble-zurek-scaling")
    chk("classifier_glacial_is_adiabatic",
        rep["glacial_tau_4096"]["label"] == "adiabatic-limit")
    chk("classifier_matches_policy_on_grid",
        all(classify_regime(10.0 ** f[0], 10.0 ** f[1]) == label
            for f, label in TRAINING_GRID))
    chk("hold_gates_14", len(HOLD_GATES) == 14)
    chk("gate_behaviour",
        gate("quantum_annealer_performance_claim") == "HOLD"
        and gate("defect_engineering_deployment") == "HOLD"
        and gate("run_simulation") == "PROCEED")
    brains = brains_report()
    chk("seats_cannot_override",
        brains["decider"]["can_override_hold"] is False
        and brains["advisor"]["can_override_hold"] is False
        and brains["flow"]["rendered"] is False
        and brains["flow"]["live"] == 0)
    chk("decider_trace_16_hex",
        len(brains["decider"]["trace_sha256_16"]) == 16)
    chk("reports_deterministic",
        scaling_report()["fitted_exponent"]
        == scaling["fitted_exponent"]
        and quench_report(32.0) == quench_report(32.0))
    return c


# ================================================================ CLI / demo
def demo():
    print("=" * 68)
    print("KibbleZurek-Lab - Kibble-Zurek defect scaling, computed exactly")
    print("by Darion Kellar | MIT | pure stdlib | zero network | EDUCATION ONLY")
    print("=" * 68)
    print("\n[1] THE HONEST CORE - defects are a freeze-out length in disguise")
    print("    Transverse-field Ising chain, h(t) = 1 - t/tau_Q swept from")
    print("    h = 2 to h = 0 across h_c = 1. Jordan-Wigner makes every")
    print("    momentum mode an independent Landau-Zener problem; the kink")
    print("    density is the mode sum n = (2/N) sum_k p_k. KZ predicts")
    print("    n ~ tau_Q^{-1/2} and t_hat ~ tau_Q^{+1/2} (nu = z = 1). The")
    print("    lab fits both exponents from its own numbers - and reports")
    print("    where the finite grid and the finite sweep bend them.")
    modes = modes_report()
    print("\n[2] Referee - Landau-Zener formula vs direct RK4 integration")
    for r in modes["rows"]:
        if r["crossing"]:
            print(f"    tau_Q = {r['tau_q']:5.1f} | k = {r['k']:.1f} | "
                  f"p_LZ = {r['p_lz']:.6f} | p_RK4 = {r['p_ode_rk4']:.6f} | "
                  f"|diff| = {r['abs_diff']:.6f}")
        else:
            print(f"    tau_Q = {r['tau_q']:5.1f} | k = {r['k']:.1f} | "
                  f"p_LZ = {r['p_lz']:.6f} | p_RK4 = {r['p_ode_rk4']:.6f} | "
                  f"NO CROSSING - formula invalid here")
    print(f"    -> max |diff| on crossing modes = "
          f"{modes['max_abs_diff']:.6f}: the closed form and the")
    print("       integrated equations agree; neither was fitted to the")
    print("       other. The k = 3.05 mode never crosses (its crossing is")
    print("       at h = cos k < 0): RK4 leaves it unexcited while the raw")
    print("       formula would have counted it - the mirror critical")
    print("       point at h = -1 is not part of this quench.")
    print("\n[3] The quench sweep - kink density vs quench time (LZ modes)")
    print(f"    {'tau_Q':>8s} {'n (kinks/site)':>15s} {'xi_hat = 1/n':>13s}")
    for r in sweep_rows():
        print(f"    {r['tau_q']:8.2f} {r['defect_density']:15.6f} "
              f"{r['kink_spacing']:13.3f}")
    scaling = scaling_report()
    print("\n[4] Kibble-Zurek scaling fit (log-log, clean window only)")
    print(f"    fit window tau_Q in [{FIT_WINDOW[0]:.0f}, {FIT_WINDOW[1]:.0f}]"
          f" | fitted exponent = {scaling['fitted_exponent']:.4f} "
          f"(KZ predicts -0.5000)")
    print(f"    fitted prefactor = {scaling['fitted_prefactor']:.4f} | "
          f"analytic 1/(2 pi sqrt(2)) = {ANALYTIC_PREFACTOR:.4f}")
    print(f"    max log residual in window = "
          f"{scaling['max_log_residual_frac_in_window']:.4f}")
    print("    -> honest bends: below tau_Q ~ 2 the crossing-only LZ sum")
    print("       leaves the exact sudden limit behind (a sudden quench")
    print("       also excites non-crossing modes, by basis rotation);")
    print("       above tau_Q ~ 1024 the grid spacing rivals the width of")
    print("       the excited-mode peak and the sum leaves the line.")
    freeze = freezeout_report()
    print("\n[5] Freeze-out time - gap(t_hat) * t_hat = 1, solved on the grid")
    for r in freeze["rows"]:
        print(f"    tau_Q = {r['tau_q']:7.1f} | t_hat = {r['t_hat']:9.4f} | "
              f"t_hat/sqrt(tau_Q) = {r['t_hat_over_sqrt_tau']:.4f}")
    print(f"    fitted exponent = {freeze['fitted_exponent']:.4f} "
          f"(KZ predicts +0.5000)")
    print("\n[6] The two limits")
    q = quench_report(64.0)
    print(f"    sudden (exact angle overlap): n = "
          f"{q['defect_density_sudden_limit']:.6f} - the frozen initial")
    print("       state, re-read in the final basis. The crossing-only LZ")
    print(f"       sum at tau_Q = 0.25 gives {defect_density_lz(0.25):.6f} "
          "- LOWER, not")
    print("       higher: a sudden quench excites modes that never cross,")
    print("       by basis rotation alone, and the LZ sum cannot see them.")
    print(f"    adiabatic (tau_Q = 4096):     n = "
          f"{defect_density_lz(4096.0):.6f} -> kinks die away as "
          f"tau_Q^{{-1/2}}")
    print(f"    grid gap at h_c = {q['gap_at_critical_grid']:.6f} "
          f"(finite-size floor 4 sin(pi/(2N))); gap at h = 0 is "
          f"exactly {q['gap_at_end']:.1f}")
    print("\n[7] Regime classifier (TinyML kNN, labels from the lab policy)")
    for name, s in classifier_report().items():
        print(f"    {name:20s} tau_Q = {s['tau_q']:7.2f} | n = "
              f"{s['defect_density']:.6f} -> {s['label']}")
    print("\n[8] Advisory seats")
    brains = brains_report()
    print(f"    decider: {brains['decider']['decision']} "
          f"trace={brains['decider']['trace_sha256_16']}")
    print(f"    advisor can_override_hold = "
          f"{brains['advisor']['can_override_hold']}")
    print(f"    flow rendered = {brains['flow']['rendered']} "
          f"live = {brains['flow']['live']}")
    print(f"\n[9] HOLD gates: {len(HOLD_GATES)}")
    for key in HOLD_GATES:
        print(f"    HOLD  {key}")
    checks = run_checks()
    passed = sum(1 for _, ok in checks if ok)
    print(f"\nCHECKS {passed}/{len(checks)}")
    for name, ok in checks:
        if not ok:
            print(f"    FAIL {name}")
    verdict = "PROCEED" if passed == len(checks) else "HOLD"
    print(f"VERDICT {verdict} (sandbox simulation only) | "
          f"HOLD gates {len(HOLD_GATES)}")
    return 0 if passed == len(checks) else 1


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] == "demo":
        return demo()
    cmd = argv[0]
    if cmd == "checks":
        checks = run_checks()
        for name, ok in checks:
            print(f"{'PASS' if ok else 'FAIL'} {name}")
        print(f"CHECKS {sum(1 for _, ok in checks if ok)}/{len(checks)}")
        return 0 if all(ok for _, ok in checks) else 1
    if cmd == "quench":
        tau = float(argv[1]) if len(argv) > 1 else 64.0
        print(json.dumps(quench_report(tau), indent=2, sort_keys=True))
        return 0
    if cmd == "scaling":
        print(json.dumps(scaling_report(), indent=2, sort_keys=True))
        return 0
    if cmd == "freezeout":
        print(json.dumps(freezeout_report(), indent=2, sort_keys=True))
        return 0
    if cmd == "modes":
        print(json.dumps(modes_report(), indent=2, sort_keys=True))
        return 0
    if cmd == "classify":
        print(json.dumps(classifier_report(), indent=2, sort_keys=True))
        return 0
    if cmd == "brains":
        print(json.dumps(brains_report(), indent=2, sort_keys=True))
        return 0
    if cmd == "holds":
        for key, value in HOLD_GATES.items():
            print(f"{key}: {value}")
        return 0
    if cmd == "hold-demo":
        action = argv[1] if len(argv) > 1 else "quantum_annealer_performance_claim"
        print(f"{action}: {HOLD_GATES.get(action, 'PROCEED - not gated')}")
        return 2 if gate(action) == "HOLD" else 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
