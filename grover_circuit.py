"""
Phase 2 — Grover's search circuit with optimal iterations.

Grover's algorithm amplifies the amplitude of the marked state |6⟩ through
repeated application of two operators:

    1. Phase oracle  U_f   — flips the sign of the marked state.
    2. Diffusion     U_s   — reflects all amplitudes about their mean.

After k ≈ (π/4)√N iterations the marked state is measured with probability
close to 1.  For N = 16 and one marked state, k = round(π) = 3.

Diffusion operator
──────────────────
U_s = 2|s⟩⟨s| − I   where |s⟩ = H^n|0⟩ is the uniform superposition.

Implemented as:
    H^n · X^n · (controlled-Z on all qubits) · X^n · H^n

The controlled-Z is realised identically to the oracle's MCZ gate.
"""

import math
from qiskit import QuantumCircuit
from oracle import build_oracle


def build_diffusion(n: int = 4) -> QuantumCircuit:
    """
    Return the n-qubit Grover diffusion operator 2|s⟩⟨s| − I.

    Args:
        n: Number of qubits (default 4).

    Returns:
        QuantumCircuit implementing the diffusion about the mean.
    """
    qc = QuantumCircuit(n, name="Diffusion")
    qc.h(range(n))
    qc.x(range(n))
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)
    qc.x(range(n))
    qc.h(range(n))
    return qc


def optimal_iterations(n: int = 4) -> int:
    """
    Return the optimal number of Grover iterations for n qubits with one marked state.

    Formula: k = round(π / 4 · √(2^n))
    For n = 4: k = round(π) = 3, giving P(success) ≈ 96 %.
    """
    return max(1, round(math.pi / 4 * math.sqrt(2 ** n)))


def build_grover_circuit(n: int = 4) -> tuple[QuantumCircuit, int]:
    """
    Assemble the full Grover circuit for finding |6⟩ in an n-qubit register.

    Args:
        n: Number of qubits (default 4, search space {0, …, 15}).

    Returns:
        (circuit, k): The full measured circuit and the number of iterations used.
    """
    k = optimal_iterations(n)
    oracle = build_oracle()
    diffusion = build_diffusion(n)

    qc = QuantumCircuit(n, n, name="Grover")
    qc.h(range(n))          # uniform superposition over all N = 2^n states

    for _ in range(k):
        qc.compose(oracle, inplace=True)
        qc.barrier()
        qc.compose(diffusion, inplace=True)
        qc.barrier()

    qc.measure(range(n), range(n))
    return qc, k
