"""
Phase 1 — Hardcoded phase oracle marking |6⟩ = |0110⟩.

6 is the first perfect number: its proper divisors (1, 2, 3) sum to itself.
The oracle applies a global phase of −1 to the state |6⟩ and leaves every
other basis state unchanged, implementing the unitary:

    U_f |x⟩ = −|x⟩  if x == 6
    U_f |x⟩ =  |x⟩  otherwise

Construction
────────────
|6⟩ = |0110⟩ in a 4-qubit register (Qiskit: qubit 3 is the MSB).
Bit pattern: q3=0, q2=1, q1=1, q0=0.

Step 1  Flip the 0-bits (q0 and q3) with X gates so |0110⟩ → |1111⟩.
Step 2  Apply a 4-qubit controlled-Z via the phase-kickback identity:
            H · MCX([q0,q1,q2], q3) · H  on q3
        This puts a −1 phase on |1111⟩.
Step 3  Uncompute Step 1 to restore |1111⟩ → |0110⟩.

All other basis states gain no net phase because the MCX does not fire
(at least one control qubit is 0 after Step 1).
"""

from qiskit import QuantumCircuit


def build_oracle() -> QuantumCircuit:
    """Return a 4-qubit phase oracle that marks |6⟩ = |0110⟩."""
    qc = QuantumCircuit(4, name="Oracle_|6⟩")

    # Step 1: flip 0-bits so the target maps to |1111⟩
    qc.x(0)  # q0 = 0 in |0110⟩
    qc.x(3)  # q3 = 0 in |0110⟩

    # Step 2: multi-controlled Z (phase-kickback through H)
    qc.h(3)
    qc.mcx([0, 1, 2], 3)
    qc.h(3)

    # Step 3: uncompute
    qc.x(0)
    qc.x(3)

    return qc
