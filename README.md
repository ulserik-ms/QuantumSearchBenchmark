# QuantumSearchBenchmark

Grover's search algorithm implemented in **Qiskit 2.x**, applied to finding perfect numbers. Benchmarked against classical linear search to demonstrate and measure the provable **O(√N) quantum speedup**.

Simulated on IBM's `AerSimulator` — success probability matched theory at **96.0%**.

**Repository:** https://github.com/ulserik-ms/QuantumSearchBenchmark

---

## Background

### Perfect Numbers

A **perfect number** is a positive integer that equals the sum of all its proper divisors (every divisor except itself).

```
6  → proper divisors: 1, 2, 3  → sum = 6  ✓  (first perfect number)
28 → proper divisors: 1, 2, 4, 7, 14 → sum = 28  ✓
12 → proper divisors: 1, 2, 3, 4, 6  → sum = 16  ✗
```

**6** is the only perfect number in the range `{0, …, 15}`, making it the natural target for a 4-qubit Grover demonstration.

---

### Grover's Algorithm

Grover's algorithm solves the **unstructured search problem**: given a function `f: {0,…,N−1} → {0,1}` with exactly one `x` where `f(x) = 1`, find `x`.

Classical search requires **O(N)** evaluations of `f` on average. Grover's algorithm achieves this in **O(√N)** — a provable quadratic speedup that is optimal for quantum search.

#### How it works

Starting from the uniform superposition `|s⟩ = H⊗ⁿ|0⟩`, the algorithm repeatedly applies two operators:

```
|s⟩ ──[Oracle]──[Diffusion]──[Oracle]──[Diffusion]── ··· ──[Measure]
```

**1. Phase oracle `U_f`** — applies a −1 phase to the marked state and leaves all others unchanged:

```
U_f |x⟩ = −|x⟩    if f(x) = 1
U_f |x⟩ =  |x⟩    otherwise
```

**2. Diffusion operator `U_s`** — reflects all amplitudes about their mean:

```
U_s = 2|s⟩⟨s| − I
```

#### Geometric picture

The algorithm operates in the 2D subspace spanned by `|target⟩` and `|rest⟩` (uniform superposition of all other states). Each oracle + diffusion cycle rotates the state vector by an angle `2θ` toward `|target⟩`, where:

```
sin(θ) = 1/√N
```

After `k` iterations, the probability of measuring the target is:

```
P(target) = sin²((2k + 1) · θ)
```

The optimal `k` that maximises this without overshooting is:

```
k = round(π / (4θ)) ≈ round(π/4 · √N)
```

For **N = 16** (4 qubits, one marked state):

```
θ = arcsin(1/4) ≈ 14.48°
k = round(π/4 · √16) = round(π) = 3
P(|6⟩) = sin²(7θ) ≈ 96%
```

---

## Implementation

The project is structured across four focused modules, each corresponding to one phase.

### Phase 1 — Phase Oracle (`oracle.py`)

The oracle must apply a −1 phase to **only** `|6⟩ = |0110⟩` and leave the other 15 basis states unchanged.

In Qiskit's qubit ordering (q3 is MSB), `|0110⟩` has:
- q3 = 0, q2 = 1, q1 = 1, q0 = 0

**Construction using phase kickback:**

```
Step 1  X(q0), X(q3)                  →  flip the 0-bits: |0110⟩ becomes |1111⟩
Step 2  H(q3) · MCX([q0,q1,q2], q3) · H(q3)  →  phase-flip |1111⟩ by −1
Step 3  X(q0), X(q3)                  →  uncompute: |1111⟩ returns to |0110⟩
```

The `H · MCX · H` sandwich is a standard implementation of multi-controlled Z without an ancilla qubit, exploiting the phase kickback identity:

```
H |1⟩ = |−⟩    →    CX flips |−⟩ to −|−⟩    →    H(−|−⟩) = −|1⟩
```

Any state other than `|0110⟩` maps to a state with at least one 0-control after Step 1, so the MCX does not fire and no phase is applied.

Oracle circuit output:
```
     ┌───┐          ┌───┐
q_0: ┤ X ├───────■──┤ X ├
     └───┘       │  └───┘
q_1: ────────────■────────
                 │
q_2: ────────────■────────
     ┌───┐┌───┐┌─┴─┐┌───┐┌───┐
q_3: ┤ X ├┤ H ├┤ X ├┤ H ├┤ X ├
     └───┘└───┘└───┘└───┘└───┘
```

### Phase 2 — Grover Circuit (`grover_circuit.py`)

The full circuit applies the oracle and diffusion `k = 3` times:

```
q0–q3: ──H──[Oracle]──[Diffusion]──[Oracle]──[Diffusion]──[Oracle]──[Diffusion]──M
```

**Diffusion operator** `2|s⟩⟨s| − I` is implemented as:

```
H⊗ⁿ · X⊗ⁿ · (multi-controlled Z) · X⊗ⁿ · H⊗ⁿ
```

This reflects all amplitudes about their mean, amplifying the marked state and suppressing all others.

| Property | Value |
|---|---|
| Qubits | 4 |
| Search space | {0, 1, …, 15} |
| Marked state | \|6⟩ = \|0110⟩ |
| Grover iterations | 3 |
| Gate count (pre-transpilation) | 92 |
| Circuit depth (post-transpilation) | 19 |

### Phase 3 — Classical Baseline (`classical_search.py`)

The comparison uses the **oracle query model**: both algorithms are measured by the number of times they evaluate `f(x)`. This is the standard model in quantum complexity theory and gives a hardware-agnostic, fair comparison.

Classical linear search on an unordered list of N items:

| Case | Oracle calls |
|---|---|
| Best | 1 |
| Average | (N + 1) / 2 = **8.5** |
| Worst | N = **16** |
| **Grover** | **3** |

The quadratic speedup factor is `(2/π)√N`, which grows unboundedly with N.

### Phase 4 — Simulation and Analysis (`analysis.py`)

The Grover circuit is transpiled and executed on Qiskit's `AerSimulator` (statevector-based, noiseless) with 8,192 shots.

Two plots are generated:

**`probability_distribution.png`** — Bar chart of all 16 measurement probabilities. After 3 iterations, `|6⟩` concentrates ~96% of total probability, while the remaining 15 states share the remaining ~4%.

![Probability Distribution](probability_distribution.png)

**`oracle_comparison.png`** — Two-panel figure:
- Left: log-log plot of oracle calls vs N for n = 1 to 20 qubits. Theory curves (O(N) and O(√N)) are overlaid with computed data points for n = 2 to 10. This project's N = 16 is highlighted.
- Right: Speedup factor (classical average / Grover queries) as a function of N, showing the growing quantum advantage.

![Oracle Comparison](oracle_comparison.png)

---

## Results

```
Optimal iterations : k = 3
P(|6⟩ = |0110⟩)   : 96.0%   ← matches theory exactly

Top 5 outcomes (8,192 shots):
  |0110⟩ (= 6)   96.0%  ████████████████████████████████████████  ← perfect number
  |0000⟩ (= 0)    0.4%
  |1011⟩ (= 11)   0.3%
  |0100⟩ (= 4)    0.3%
  |1100⟩ (= 12)   0.3%

Oracle call comparison (N = 16):
  Grover    →   3 oracle calls
  Classical →   8.5 oracle calls (average)
  Speedup   →   2.8×
```

---

## Project Structure

```
QuantumSearchBenchmark/
├── oracle.py            # Phase 1: hardcoded phase oracle marking |6⟩ = |0110⟩
├── grover_circuit.py    # Phase 2: diffusion operator and full Grover circuit
├── classical_search.py  # Phase 3: linear search with oracle call counter
├── analysis.py          # Phase 4: AerSimulator run and matplotlib plots
├── main.py              # Entry point — orchestrates all four phases
├── requirements.txt
└── README.md
```

---

## How to Run

```bash
conda activate qiskit          # activate your Qiskit environment
cd QuantumSearchBenchmark
pip install -r requirements.txt
python main.py
```

Output: console summary + two PNG plots saved in the project directory.

---

## NISQ Limitations

The 96% success rate shown here is from a **noiseless simulator**. On real quantum hardware (NISQ devices), performance degrades for several reasons:

| Source | Effect |
|---|---|
| Gate errors (~0.1–1%) | Each gate adds depolarising noise; errors accumulate with circuit depth |
| Readout errors (~1–5%) | Measured bitstrings are randomly flipped |
| Decoherence (T1, T2) | Qubit state decays during execution |
| Limited connectivity | Extra SWAP gates increase depth and total error |

For this circuit (depth 19, 3 Grover iterations), real hardware would still produce a recognisably amplified `|6⟩` peak. For larger N the circuit depth scales as `O(n · √N)` — at n = 10 qubits and ~25 iterations the circuit becomes too deep for today's devices to run reliably without error mitigation.

**The full quadratic advantage of Grover's algorithm will be realised only on fault-tolerant quantum computers**, where logical qubits with error correction allow deep circuits to run with negligible effective error rates.

---

## Key Insight

Quantum speedup lives in the **query complexity model** — it counts oracle evaluations, not wall-clock time. For small N, the overhead of state preparation and quantum measurement can outweigh the benefit. The advantage becomes decisive as N grows, which is why Grover's algorithm matters for large-scale applications: database search, cryptographic key search, optimisation oracles, and as a subroutine in more complex quantum algorithms.
