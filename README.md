![KibbleZurek-Lab cover](assets/cover.png)

# KibbleZurek-Lab 🧊⚛️

**Kibble-Zurek Lab — Defect Scaling Across a Quantum Critical Point, Computed Exactly** — by Darion Kellar

KibbleZurek-Lab is an **educational Kibble-Zurek mechanism lab** in ONE pure-Python file. It takes the transverse-field Ising chain — H = −Σ σᶻσᶻ − h Σ σˣ, critical at h_c = 1 — and quenches the field linearly, h(t) = 1 − t/τ_Q, from h = 2 down to h = 0, straight across the critical point. Jordan-Wigner turns the chain into free fermions, so **every momentum mode is an independent two-level Landau-Zener problem**, and the kink (defect) density is the exact mode sum n = (2/N) Σ_k p_k over a 1024-site grid — computed, never hardcoded. 🧮

Then it grades the Kibble-Zurek prediction against its own numbers: with ν = z = 1 the theory says **n ~ τ_Q^(−1/2)** and **freeze-out time t̂ ~ τ_Q^(+1/2)**. The lab fits both exponents from its computed sweep — **−0.5011** and **+0.4989** — and referees the Landau-Zener formula against direct RK4 integration of the mode Schrödinger equations, against an independently computed sudden-quench limit, and against a full RK4-integrated density. It also catches the two traps the textbook formula sets: at fast quenches the exact sudden limit excites modes the crossing-only sum cannot see, and integrated blindly over the whole Brillouin zone the LZ formula **double-counts** — its k ≈ π peak belongs to the mirror critical point at h = −1, which this quench never reaches. 🔬

Honest scope, stated up front: this is an **exact solution of a labelled teaching model**, not a measurement of any material or annealer. Nothing here characterises a real device, a real magnet, or the early universe. Every real-world use sits behind a permanent HOLD gate (14 total). 🔒

[![CI](https://github.com/kimanicollier44-cmyk/KibbleZurek-Lab/actions/workflows/ci.yml/badge.svg)](https://github.com/kimanicollier44-cmyk/KibbleZurek-Lab/actions/workflows/ci.yml)
[![Docker Publish](https://github.com/kimanicollier44-cmyk/KibbleZurek-Lab/actions/workflows/docker-publish.yml/badge.svg)](https://github.com/kimanicollier44-cmyk/KibbleZurek-Lab/actions/workflows/docker-publish.yml)

> ℹ️ These are the **live** workflow badges for this repo. They activate as soon as the `ci.yml` and `docker-publish.yml` files from the paste pack are pasted into `.github/workflows/` — until then they have nothing to report yet.

## 🧰 Tech Stack Badges & Full Architecture Tech Stack

### 💻 Core Programming Languages & Core Systems

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Stdlib Only](https://img.shields.io/badge/Dependencies-Zero-2ea44f)
![Network](https://img.shields.io/badge/Network-Zero-2ea44f)
![Deterministic](https://img.shields.io/badge/Deterministic-Byte--Identical-2ea44f)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Fit](https://img.shields.io/badge/Fitted%20exponent--0.5011%20vs%20--0.5-2ea44f)
![Modes](https://img.shields.io/badge/Modes-512%20LZ%20problems%2C%20RK4--refereed-2ea44f)

- 🐍 Python 3.12, pure standard library (`math`, `hashlib`, `json`, `sys`) — zero dependencies, zero network, deterministic (double-run byte-identical)
- ⚛️ Free-fermion core from scratch: Jordan-Wigner mode decomposition (antiperiodic grid k = (2m+1)π/N, N = 1024), Bogoliubov angles, exact ground/excited spinors, the Landau-Zener probability exp(−2π τ_Q sin²k), and an RK4 integrator for the mode Schrödinger equations that referees the closed form
- 🎯 Scaling machinery: kink density as the crossing-only mode sum, freeze-out time by bisection on the *computed* grid gap (gap(t̂)·t̂ = 1), log-log least-squares fits with the fit window and residuals printed, and an exact sudden-quench density from Bogoliubov-angle overlaps
- 🧠 TinyML kNN quench-regime classifier (from scratch, stdlib, distance-weighted): sudden-quench / kibble-zurek-scaling / adiabatic-limit / grid-limited from (log₁₀ τ_Q, log₁₀ n), labels from the lab's own policy
- 🪑 Council seats: Gemini Argon 4 DECIDER (names-only, tighten-only) + Muse advisor (never overrides HOLD) + Google Flow plan-only (rendered = False, live = 0)

### ⛓️ Web3 & Infrastructure

- 🚫 **Not applicable — honestly.** No blockchain, no Web3, no tokens: the "infrastructure" in this lab is exact arithmetic on free-fermion modes inside one offline file. Real-hardware deployment is a permanent HOLD gate, not a feature. No fake badges here.

### ⚙️ Platform Support & Hardware Architecture

![Linux](https://img.shields.io/badge/Linux-Any-FCC624?logo=linux&logoColor=black)
![macOS](https://img.shields.io/badge/macOS-Any-000000?logo=apple&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-Any-0078D6?logo=windows&logoColor=white)

- 🖥️ Pure Python — runs anywhere Python 3.12+ runs (Linux, macOS, Windows), plus the `python:3.12-slim` Docker image
- 🔒 No hardware is controlled, ever: real magnets, annealers, and cryostats are permanent HOLD gates (see the gate table below)

### ⚡ Low-Level Infrastructure & Performance

- 🚫 **No low-level code — honestly.** No C, no C++, no GPU, no compiled extensions: this is one interpreted Python file on purpose, so every mode probability can be read, checked, and diffed. Performance here means honest algorithms — a closed-form LZ sum for the sweep, RK4 integration spent only where it referees something, and bisection on a computed gap — all deterministic and byte-identical between runs.

### 🛠️ DevOps & Build Tools

![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI%20%2B%20Publish-2088FF?logo=githubactions&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-19%20passed-0A9EDC?logo=pytest&logoColor=white)
![Git](https://img.shields.io/badge/Git-Version%20Control-F05032?logo=git&logoColor=white)

- 🐳 Docker (`python:3.12-slim`), GitHub Actions CI + Docker Publish (delivered in the paste pack)
- 🎯 Target image: `credkellar/kibblezurek-lab:latest`
- 🧪 Tests: `pytest` (19 tests) + the built-in CHECKS suite (135 checks) in `main.py`

### ☁️ Cloud Providers

- 🚫 **None — honestly.** No cloud provider is used or needed: the lab runs fully offline on your own machine or in a local Docker container. Docker Hub appears only as the registry the publish workflow pushes the image to.

## What this does?

1. 🧮 **The mode kit, refereed first** — each momentum mode is H_k = A_k τ_z + B_k τ_x with A_k = 2(h − cos k), B_k = 2 sin k. The exact ground/excited spinors are verified as eigenvectors (Hψ = ∓Λψ) and as an orthonormal pair on a 5×5 (k, h) grid *before* any probability trusts them, and the chain gap is checked against two closed forms: exactly **2** at h = 0, and the finite-size floor **4 sin(π/(2N)) = 0.006136** at h_c.
2. 📐 **The Landau-Zener probability, derived not quoted** — with diabatic slope |dA/dt| = 2/τ_Q and coupling B = 2 sin k, the standard LZ form gives p_k = exp(−2π τ_Q sin²k). The lab derives it in the docstring from v = 4/τ_Q and Δ = 2 sin k, then spends RK4 integration to referee it (step 3) instead of believing it.
3. ⚖️ **The referee: RK4 vs the formula** — for crossing modes at τ_Q = 2 the two routes agree to **0.0248** worst-case (the honest price of a finite sweep vs the formula's infinite one); at τ_Q = 8 they agree to **0.0005**. Neither number was fitted to the other — one is a closed form, the other is 4th-order Runge-Kutta on i ∂_t ψ = H_k(t) ψ from the exact initial spinor.
4. 🪤 **The mirror-point trap, caught** — the mode k = 3.05 has its crossing at h = cos k < 0, *outside* the swept window. The raw LZ formula assigns it p = **0.656712**; RK4 leaves it at **0.000002**. Integrated over the whole zone, the formula's k ≈ π peak belongs to the mirror critical point at h = −1 — so the density sum counts **crossing modes only**, and CHECKS pin both halves of that statement.
5. 🗺️ **The quench sweep** — 15 quench times from τ_Q = 0.25 to 4096: n falls from **0.264504** to **0.001758**, monotone at every step, with the mean kink spacing ξ̂ = 1/n growing from 3.8 to 568.7 sites. The density ratio n(64)/n(256) = **2.00** — quadruple the quench time, halve the defects, before any fit is drawn.
6. 📈 **The KZ scaling fit** — log-log least squares over the clean window τ_Q ∈ [8, 512]: fitted exponent **−0.5011** against the predicted −0.5, fitted prefactor **0.1132** against the single-crossing analytic value 1/(2π√2) = **0.1125** (the often-quoted 1/(π√2) counts both zone peaks and belongs to a quench that also crosses h = −1), max log residual in window **0.0004**.
7. 🧊 **Freeze-out, solved not asserted** — t̂ is bisected from the *computed* grid gap via gap(t̂)·t̂ = 1: t̂/√τ_Q = **0.7071 = 1/√2** across the table, fitted exponent **+0.4989** over τ_Q ∈ [16, 1024] — and the honest drift is printed too: at τ_Q = 4096 the ratio sags to **0.6938** as the finite-size gap floor starts to matter.
8. ⚡ **The sudden limit, computed a third way** — an instantaneous quench moves nothing; it only rotates the basis. The exact angle-overlap sum gives n_sudden = **0.370671**, and RK4 at τ_Q = 0.02 meets the same formula mode-by-mode. Note the direction of the disagreement: the crossing-only LZ sum at τ_Q = 0.25 gives **0.264504 — lower** than sudden, because a sudden quench also excites non-crossing modes by pure basis rotation, and the lab says so instead of rounding it away.
9. 🐢 **The adiabatic limit** — at τ_Q = 4096 the density is down to **0.001758** and still falling on the τ_Q^(−1/2) line: slow enough quenches really do heal the chain, at exactly the rate KZ prices. The full-RK4 density at τ_Q = 16 (**0.028266**, every mode integrated on a 128-site grid) lands within **0.2%** of the LZ sum (**0.028206**) — the headline route and the brute-force route agree.
10. 🏷️ **Regime classifier + seats + checks** — a from-scratch distance-weighted kNN labels quenches sudden-quench / kibble-zurek-scaling / adiabatic-limit / grid-limited from the lab's own policy (it agrees with the policy on every grid point), with Argon 4 DECIDER (sha256 trace), Muse advisor, Google Flow plan-only, and a built-in CHECKS suite (135 checks).

## 🗺️ How it works — diagram per script

### `main.py` — mode kit & referees

```mermaid
flowchart TD
    A[CLI: demo / checks / quench / scaling] --> B[Mode kit: A_k, B_k, spinors, Bogoliubov angles]
    B --> C[LZ probability exp of -2 pi tau_Q sin^2 k]
    B --> D[RK4 integration of mode Schroedinger eq]
    D -->|referees| C
    B --> E[Sudden limit: angle overlaps]
    C --> F[Crossing-only density sum]
    D --> F
```

### `main.py` — scaling, freeze-out & verdict

```mermaid
flowchart TD
    A[Sweep: 15 quench times] --> B[Density n and spacing 1/n]
    B --> C[Log-log fit on clean window: exponent -0.5011]
    D[Grid gap by mode minimum] --> E[Bisection: gap times t_hat = 1]
    E --> F[Freeze-out fit: exponent +0.4989]
    C --> G[kNN Regime Classifier]
    F --> G
    G --> H[Argon 4 DECIDER + Claude Advisor]
    H --> I{HOLD Gates x14}
    I -->|real annealers / materials| J[HOLD - exit 2]
    I -->|sandbox sim| K[CHECKS + VERDICT PROCEED]
```

### `tests/test_main.py` — verification

```mermaid
flowchart LR
    A[pytest] --> B[Spinor + gap closed-form tests]
    A --> C[LZ vs RK4 + trap + sudden tests]
    A --> D[Fit + freeze-out + density tests]
    A --> E[Classifier + HOLD gate tests]
    B --> F[19 passed]
    C --> F
    D --> F
    E --> F
```

### `conftest.py` — test path setup

```mermaid
flowchart LR
    A[conftest.py] --> B[Insert project root into sys.path]
    B --> C[tests import main.py directly]
```

### `Dockerfile` + CI flow — container & publish

```mermaid
flowchart LR
    A[python:3.12-slim] --> B[COPY project]
    B --> C[CMD python3 main.py demo]
    D[Push to main] --> E[ci.yml: pytest]
    D --> F[docker-publish.yml: buildx + login]
    F --> G[Push credkellar/kibblezurek-lab:latest]
```

## Why is this cool?

1. 🎯 The KZ exponent is **fitted, not recited**: −0.5011 against a predicted −0.5, from a density that was itself summed mode by mode — the theory is graded by the computation, not decorated by it.
2. 🪤 It catches a **real textbook trap**: the LZ integral over the full Brillouin zone silently counts the mirror critical point at h = −1. The lab proves it with one mode (formula 0.657, integration 0.000002) and fixes the sum.
3. ⚖️ Three independent routes to the same physics — closed-form LZ, RK4 integration, Bogoliubov-angle overlaps — and the lab publishes **where they disagree** (0.0248 at fast quench, the sudden-limit direction) instead of cherry-picking the route that flatters it.
4. 🧊 Freeze-out is **solved from the computed gap**, finite-size floor included, and the solution lands on t̂ = √(τ_Q/2) to four digits before it honestly drifts at the slowest quench.
5. 📐 The prefactor is right for the *right reason*: 1/(2π√2) for a single crossing, with the factor-of-2 against the commonly quoted value explained by one sentence about zone peaks.
6. 🗺️ The sweep is a **proof by exhaustion you can rerun**: 15 quench times, monotone densities, ratio exactly 2 per factor of 4 in τ_Q, byte-identical between runs.
7. ⚡ The sudden limit is a **third computation**, not a footnote: an instantaneous quench computed from pure geometry (angle overlaps) that RK4 independently meets at τ_Q = 0.02.
8. 🧮 The numerics are **refereed before they are trusted**: spinors against the eigenvalue equation, the gap against two closed forms, the formula against integration — the lab grades its own tools first.
9. 🏷️ The classifier's labels come from the lab's **own policy** (thresholds on τ_Q and n), and the test suite asserts the kNN agrees with that policy on every grid point — no hand-labelled training data.
10. 🎯 Deterministic end to end: run it twice, get byte-identical output — a scaling law you can diff.

## What problems this solves?

1. ❌ **Problem:** KZ scaling is usually quoted as a slogan ("defects go like the square root of the quench time"). ✅ **Solution:** The exponent is fitted from a computed sweep and printed next to the prediction (−0.5011 vs −0.5), with the fit window and residuals shown.
2. ❌ **Problem:** The LZ formula gets integrated over the whole Brillouin zone without asking which modes actually cross. ✅ **Solution:** The crossing test is explicit (`H_END < cos k < H_START`), the k ≈ π peak is named as the mirror critical point's, and RK4 pins the non-crossing modes at zero.
3. ❌ **Problem:** "Exact solution" claims rest on one formula believed on sight. ✅ **Solution:** Every headline number has a second route: LZ vs RK4 per mode, LZ sum vs full-RK4 density (0.2% apart), sudden formula vs RK4 at τ_Q = 0.02.
4. ❌ **Problem:** Freeze-out time is asserted from the scaling relation t̂ ~ √τ_Q. ✅ **Solution:** t̂ is bisected out of the computed grid gap via gap(t̂)·t̂ = 1, and its own exponent is fitted (+0.4989) rather than assumed.
5. ❌ **Problem:** Finite-size effects are mentioned in a footnote, if at all. ✅ **Solution:** The gap floor 4 sin(π/(2N)) is a checked closed form, and the t̂/√τ_Q drift to 0.6938 at τ_Q = 4096 is printed in the demo table.
6. ❌ **Problem:** Fast-quench behaviour gets extrapolated from the scaling law. ✅ **Solution:** The sudden limit is computed exactly from angle overlaps (n = 0.370671), and the direction of its disagreement with the LZ sum is explained — basis rotation excites modes that never cross.
7. ❌ **Problem:** Simulation numbers get laundered into annealer benchmarks or materials data. ✅ **Solution:** `simulation_as_measurement_claim`, `quantum_annealer_performance_claim`, and 12 sibling HOLD gates return exit code 2 for every real-world use, permanently.
8. ❌ **Problem:** Prefactors are quoted from reviews with the wrong quench geometry. ✅ **Solution:** The lab derives its own prefactor for a single crossing (1/(2π√2) = 0.1125) and shows the fitted 0.1132 landing on it.
9. ❌ **Problem:** "Adiabatic limit" is a phrase, not a number. ✅ **Solution:** n(τ_Q = 4096) = 0.001758 is computed and shown still riding the τ_Q^(−1/2) line — healing at exactly the priced rate.
10. ❌ **Problem:** Defect demos quietly imply a product, a material, or a cosmology result. ✅ **Solution:** The first line of every report states this is an exact solution of a teaching model — and `cosmological_analogy_claim` is a HOLD gate.

## How to install this?

1. 📋 Clone or download this project folder.
2. 🐍 Make sure Python 3.12+ is installed: `python3 --version`
3. ▶️ Run the full demo + checks (no arguments needed):

```bash
python3 main.py
```

4. 🧪 Run the test suite:

```bash
pip install pytest
python3 -m pytest -q
```

5. 🎛️ Try the other commands:

```bash
python3 main.py checks      # 135 built-in checks
python3 main.py quench      # one quench (tau_Q = 64) report (JSON)
python3 main.py quench 16   # one quench at tau_Q = 16 (JSON)
python3 main.py scaling     # sweep + KZ scaling fit (JSON)
python3 main.py freezeout   # freeze-out times + fit (JSON)
python3 main.py modes       # LZ vs RK4 referee table (JSON)
python3 main.py classify    # kNN regime classifier report
python3 main.py brains      # Argon 4 + Muse + Flow seats
python3 main.py holds       # list all 14 HOLD gates
python3 main.py hold-demo   # exits 2 - gated actions stay HOLD
```

6. 🐳 Or run it in Docker:

```bash
docker build -t credkellar/kibblezurek-lab:latest .
docker run --rm credkellar/kibblezurek-lab:latest
```

## Requirements

- 🐍 Python 3.12 or newer
- 📦 Dependencies: **none** (standard library only)
- 🌐 Network: **none** — fully offline
- 🧪 For tests only: `pytest`
- 🐳 Optional: Docker

## FULL project structure tree

```text
kibblezurek-lab/
├── main.py                  # the whole lab: JW mode kit, LZ probabilities, RK4 referee, sudden limit, density sums, freeze-out, fits, classifier, seats, HOLD gates
├── conftest.py              # puts the project root on sys.path for tests
├── tests/
│   └── test_main.py         # 19 pytest tests: spinors, gaps, LZ vs RK4, trap, sudden, fits, gates, determinism
├── assets/
│   └── cover.png            # README cover image (2736 x 912)
├── Dockerfile               # python:3.12-slim, runs the demo
├── .gitignore               # __pycache__/, .pytest_cache/, *.pyc
└── README.md                # this file
```

> 📦 Delivered separately as paste packs (not in this tree): `.github/workflows/ci.yml` + `docker-publish.yml`, and the Docker Hub pack (100-char description, 350-char About, overview, categories).

## 🔒 HOLD gates — all 14, permanent

| # | Gate | What stays held |
|---|------|-----------------|
| 1 | `real_hardware_quench_claim` | No claim about the quench behaviour of any real magnet, annealer, or cryogenic device |
| 2 | `quantum_annealer_performance_claim` | No performance or time-to-solution claim for any quantum annealer |
| 3 | `defect_engineering_deployment` | No deploying defect-density recipes onto real materials or fabrication |
| 4 | `materials_certification_claim` | No certifying a material's defect density, quality, or grade |
| 5 | `cosmological_analogy_claim` | No cosmic-string or early-universe claims from a 1D chain simulation |
| 6 | `superconductor_design_claim` | No superconductor, vortex-pinning, or critical-current design claims |
| 7 | `quantum_advantage_certification` | No certifying quantum advantage for any device, algorithm, or vendor |
| 8 | `phase_transition_control_claim` | No controlling or optimising a real phase transition from this model |
| 9 | `cryogenics_protocol_claim` | No cryogenic or laboratory quench protocols derived from this simulation |
| 10 | `product_benchmark_claim` | No product benchmark or marketing figure from lab numbers |
| 11 | `investment_claim` | No investment claims; a lab model is not a prospectus |
| 12 | `simulation_as_measurement_claim` | Simulated densities must never be presented as measured data |
| 13 | `fusion_materials_claim` | No fusion or plasma-facing materials claims from this model |
| 14 | `standards_compliance_claim` | No claim of compliance with any materials, metrology, or quantum standard |

🧑‍⚖️ **Council seats:** Gemini Argon 4 Extended Thinking — DECIDER (names-only, tighten-only, MAP → MODEL → STRESS → DECIDE, sha256 trace, `can_override_hold = False`) · Muse — advisor (`can_override_hold = False`) · Google Flow — plan-only (`rendered = False`, `live = 0`).

✅ **Verification:** pytest **19 passed** (project + clean copy) · built-in CHECKS **135/135** · double-run output **byte-identical** · `hold-demo` exits **2** · `main.py` **779 lines**, pure stdlib, zero network.

## 🧒 5th-grade English section

Imagine a long line of tiny magnets, all pointing the same way because a big magnet nearby is forcing them to. Now you slowly turn the big magnet down. At some point the little magnets have to choose a new direction — but they can only "talk" to their nearest neighbours. 🧲

- If you turn the field down **very slowly**, the whole line agrees and flips together — almost no mistakes. 🐢
- If you go **faster**, the line breaks into patches. Each patch picks a direction on its own, and where two patches disagree, a mistake — a **kink** — is stuck in the line forever. 🧩
- This lab discovered the rule for how many kinks you get: **go 4 times slower, get half as many kinks.** It didn't just believe the rule — it computed every single magnet-wave exactly, fitted the rule from its own numbers (−0.5011, and the rule says −0.5), and checked its math three different ways. 📈
- There is a **freeze-out moment**: right near the change point, the magnets get too "tired" to keep up, and whatever pattern exists at that moment is the one that gets frozen in. The lab computes that moment too, and it grows like the square root of the quench time, just like the rule says. 🧊
- The lab even caught a **trap in the famous formula**: used carelessly, the formula counts defects from a second change point that this experiment never reaches. The lab shows the trap with real numbers and fixes it. 🪤
- This project is a **pretend lab on a computer**. It does not measure any real magnet. It teaches how nature decides how many defects a rushed phase change leaves behind — and how to prove it. 💻

---

MIT © 2026 Darion Kellar · KibbleZurek-Lab — educational simulation only 🧊
