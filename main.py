"""
QuantumSearchBenchmark — entry point.

Run from the project directory:
    python main.py

Phases
──────
1  oracle.py          Hardcoded phase oracle marking |6⟩ = |0110⟩
2  grover_circuit.py  Grover circuit with optimal iterations (~3)
3  classical_search.py  Classical linear search baseline
4  analysis.py        Simulation + probability and complexity plots
"""

import os
import sys

# Allow running from any working directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from oracle import build_oracle
from grover_circuit import build_grover_circuit, optimal_iterations
from classical_search import linear_search, expected_classical_queries, is_perfect
from analysis import run_simulation, plot_probability_distribution, plot_oracle_comparison

DIVIDER = "=" * 64
SECTION  = "─" * 64
N = 16


def main() -> None:
    print(DIVIDER)
    print("  QuantumSearchBenchmark")
    print("  Grover's Algorithm  vs  Classical Linear Search")
    print(DIVIDER)

    # ── Phase 1: Oracle ───────────────────────────────────────────────────────
    print("\nPhase 1 — Phase Oracle")
    print(SECTION)
    oracle = build_oracle()
    print(oracle.draw(output="text", fold=80))
    print("Oracle marks |6⟩ = |0110⟩  (6 is perfect: 1 + 2 + 3 = 6)")

    # ── Phase 2: Grover circuit ───────────────────────────────────────────────
    print(f"\nPhase 2 — Grover Circuit  (N = {N}, n = 4 qubits)")
    print(SECTION)
    k = optimal_iterations(n=4)
    qc, _ = build_grover_circuit(n=4)
    print(f"Optimal iterations : k = round(π/4 · √{N}) = {k}")
    print(f"Expected P(|6⟩)    : ≈ sin²((2k+1)·arcsin(1/√{N})) ≈ 96 %")
    print(f"Circuit depth      : {qc.depth()} gates (before transpilation)")
    print(f"Total gate count   : {sum(qc.count_ops().values())}")

    # ── Phase 3: Classical baseline ───────────────────────────────────────────
    print(f"\nPhase 3 — Classical Linear Search  (search space: 1 … {N})")
    print(SECTION)
    search_space = list(range(1, N + 1))
    found, actual_queries = linear_search(search_space)
    avg_q = expected_classical_queries(N)
    print(f"Found              : {found}  (is_perfect({found}) = {is_perfect(found)})")
    print(f"Queries used       : {actual_queries}  (target was at position {actual_queries})")
    print(f"Average case       : {avg_q:.1f} oracle calls")
    print(f"Worst case         : {N} oracle calls")
    print(f"Grover uses        : {k} oracle calls")
    print(f"Speedup over avg   : {avg_q / k:.1f}×")

    # ── Phase 4: Simulation and plots ─────────────────────────────────────────
    print(f"\nPhase 4 — AerSimulator + Analysis Plots")
    print(SECTION)
    print("Running Grover simulation... ", end="", flush=True)
    counts, iterations, depth = run_simulation()
    print("done.")

    total = sum(counts.values())
    success_prob = counts.get("0110", 0) / total * 100
    print(f"Shots              : {total}")
    print(f"Transpiled depth   : {depth}")
    print(f"P(|6⟩ = |0110⟩)   : {success_prob:.1f} %  (theoretical ≈ 96 %)")

    print("\nTop 5 outcomes:")
    for state, cnt in sorted(counts.items(), key=lambda x: -x[1])[:5]:
        bar = "█" * int(cnt / total * 40)
        marker = "  ← perfect number" if state == "0110" else ""
        print(f"  |{state}⟩ (= {int(state, 2):2d})  {cnt/total*100:5.1f}%  {bar}{marker}")

    print("\nGenerating plots...")
    plot_probability_distribution(counts, iterations)
    plot_oracle_comparison(iterations)

    print(DIVIDER)
    print("Done.  See probability_distribution.png and oracle_comparison.png")
    print(DIVIDER)


if __name__ == "__main__":
    main()
