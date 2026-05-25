"""
Phase 4 — Simulation and analysis plots.

Two figures are produced:

    1. probability_distribution.png
       Bar chart of all 16 measurement outcomes after Grover's circuit.
       Highlights |6⟩ = |0110⟩ and the uniform baseline.

    2. oracle_comparison.png
       Left panel  — log-log plot of oracle calls vs N:
                     O(N) classical vs O(√N) Grover, theory + actual data.
       Right panel — speedup factor (classical / quantum) vs N.
"""

import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from qiskit_aer import AerSimulator
from qiskit import transpile

from grover_circuit import build_grover_circuit, optimal_iterations

SHOTS = 8_192
TARGET_STATE = "0110"   # |6⟩ in Qiskit's MSB-first result format
N = 16                  # search space size


# ── Simulation ────────────────────────────────────────────────────────────────

def run_simulation() -> tuple[dict, int, int]:
    """
    Transpile and run the Grover circuit on the ideal AerSimulator.

    Returns:
        (counts, iterations, circuit_depth)
    """
    qc, k = build_grover_circuit(n=4)
    sim = AerSimulator()
    transpiled = transpile(qc, sim, optimization_level=1)
    counts = sim.run(transpiled, shots=SHOTS).result().get_counts()
    return counts, k, transpiled.depth()


# ── Plot 1: Probability distribution ─────────────────────────────────────────

def plot_probability_distribution(
    counts: dict,
    iterations: int,
    save_path: str = "probability_distribution.png",
) -> None:
    """
    Bar chart of all 16 basis-state measurement probabilities.

    The marked state |6⟩ = |0110⟩ is shown in red; all others in blue.
    A dashed line marks the uniform probability 1/N = 6.25 %.
    """
    labels = [format(i, "04b") for i in range(N)]
    probs = [counts.get(lbl, 0) / SHOTS * 100 for lbl in labels]
    colors = ["#E53935" if lbl == TARGET_STATE else "#90CAF9" for lbl in labels]

    fig, ax = plt.subplots(figsize=(13, 5))

    ax.bar(range(N), probs, color=colors, edgecolor="white", linewidth=0.6)
    ax.axhline(
        100 / N,
        color="gray", linestyle="--", linewidth=1.2, alpha=0.8,
        label=f"Uniform baseline 1/N = {100/N:.2f}%",
    )

    # Annotate the marked state
    idx = int(TARGET_STATE, 2)
    ax.annotate(
        f"|{TARGET_STATE}⟩ = |6⟩\n{probs[idx]:.1f}%",
        xy=(idx, probs[idx]),
        xytext=(idx + 2, probs[idx] - 8),
        arrowprops=dict(arrowstyle="->", color="#B71C1C", lw=1.5),
        color="#B71C1C", fontsize=11, fontweight="bold",
    )

    ax.set_xticks(range(N))
    ax.set_xticklabels(
        [f"|{lbl}⟩\n{int(lbl,2)}" for lbl in labels],
        fontsize=7.5,
    )
    ax.set_xlabel("Basis State  |binary⟩  (decimal)", fontsize=11)
    ax.set_ylabel("Measurement Probability (%)", fontsize=11)
    ax.set_title(
        f"Grover's Search — Probability Distribution after {iterations} Iterations\n"
        f"Search space: {{0 … 15}}  |  Marked: |6⟩ = |0110⟩  (first perfect number: 1+2+3=6)",
        fontsize=11,
    )
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.25)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    print(f"  Saved → {save_path}")
    plt.show()


# ── Plot 2: Oracle call comparison ────────────────────────────────────────────

def plot_oracle_comparison(
    grover_queries: int,
    save_path: str = "oracle_comparison.png",
) -> None:
    """
    Two-panel figure comparing Grover O(√N) vs classical O(N) oracle calls.

    Left  — log-log plot: theory curves + actual data points.
    Right — speedup factor (classical / quantum) as N grows.
    """
    # Theoretical curves for n = 1 … 20
    n_theory = np.arange(1, 21)
    N_theory = 2.0 ** n_theory
    classical_theory = (N_theory + 1) / 2
    grover_theory = np.pi / 4 * np.sqrt(N_theory)

    # Actual data for n = 2 … 10
    n_actual = np.arange(2, 11)
    N_actual = 2.0 ** n_actual
    grover_actual = np.array([optimal_iterations(n) for n in n_actual])
    classical_actual = (N_actual + 1) / 2

    fig = plt.figure(figsize=(14, 5))
    fig.suptitle(
        "Quantum vs Classical Search — Oracle Call Complexity",
        fontsize=13, fontweight="bold",
    )
    gs = gridspec.GridSpec(1, 2, wspace=0.35)

    # ── Left: queries vs N ────────────────────────────────────────────────────
    ax1 = fig.add_subplot(gs[0])
    ax1.loglog(N_theory, classical_theory, "r-",  lw=2, alpha=0.4, label="Classical O(N) — theory")
    ax1.loglog(N_theory, grover_theory,    "b-",  lw=2, alpha=0.4, label="Grover O(√N) — theory")
    ax1.loglog(N_actual, classical_actual, "rs",  ms=7, label="Classical (avg case, actual)")
    ax1.loglog(N_actual, grover_actual,    "b^",  ms=7, label="Grover (optimal k, actual)")

    # Highlight this project's N = 16
    classical_16 = (N + 1) / 2
    ax1.scatter([N], [classical_16],  color="red",  s=130, zorder=6)
    ax1.scatter([N], [grover_queries], color="blue", s=130, zorder=6)
    ax1.axvline(N, color="green", linestyle=":", lw=1.4, alpha=0.7)
    ax1.annotate(
        f"This project\nN={N}",
        xy=(N, grover_queries), xytext=(N * 2.5, grover_queries * 2),
        arrowprops=dict(arrowstyle="->", color="green"),
        color="green", fontsize=9,
    )

    ax1.set_xlabel("Database Size N", fontsize=11)
    ax1.set_ylabel("Oracle Calls", fontsize=11)
    ax1.set_title("Query Complexity (log-log)", fontsize=11)
    ax1.legend(fontsize=8)
    ax1.grid(True, alpha=0.25)

    # ── Right: speedup factor ─────────────────────────────────────────────────
    ax2 = fig.add_subplot(gs[1])
    speedup_theory = classical_theory / grover_theory
    speedup_actual = classical_actual / grover_actual
    speedup_16 = classical_16 / grover_queries

    ax2.loglog(N_theory, speedup_theory, "g-",  lw=2, alpha=0.4, label="Theoretical speedup ~√N·(2/π)")
    ax2.loglog(N_actual, speedup_actual, "g^",  ms=7, label="Actual speedup")
    ax2.scatter(
        [N], [speedup_16], color="green", s=130, zorder=6,
        label=f"N={N}: {speedup_16:.1f}× speedup",
    )

    ax2.set_xlabel("Database Size N", fontsize=11)
    ax2.set_ylabel("Speedup  (Classical Queries / Grover Queries)", fontsize=11)
    ax2.set_title("Quantum Speedup Factor vs N", fontsize=11)
    ax2.legend(fontsize=8)
    ax2.grid(True, alpha=0.25)

    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    print(f"  Saved → {save_path}")
    plt.show()
