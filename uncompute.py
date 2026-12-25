# Uncompute: building U_f from real gates
#
# Goal: make black-box gates U_f|x>|y> = |x>|y XOR f(x)> out of CNOT and
# Toffoli gates, using one scratch qubit a that starts at 0.
#
# Pattern (Watrous, Lesson 6):
#   1. compute   - put a partial result into a
#   2. use       - change y using a
#   3. uncompute - repeat step 1 in reverse order, so a is 0 again
#
# Why step 3: a leftover value in a records something about x. That can stop
# amplitudes from cancelling in the final H, giving wrong answers.
#
# clean=False skips step 3, to show what goes wrong.
#
# Qubit order: x first, then y, then a.

from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Operator


# Wraps a circuit as one gate named U_f, which the simulator accepts
def as_gate(qc):
    return UnitaryGate(Operator(qc), label="U_f")


# Deutsch-Jozsa oracle: f = (x0 AND x1) XOR x2, which is balanced
# Qubits: x0 x1 x2 = 0 1 2, y = 3, a = 4
def dj_oracle(clean=True):
    qc = QuantumCircuit(5)

    # Compute: a = x0 AND x1
    qc.ccx(0, 1, 4)

    # Use: add a into y, then add x2 into y
    qc.cx(4, 3)
    qc.cx(2, 3)

    # Uncompute: the same Toffoli returns a to 0
    if clean:
        qc.ccx(0, 1, 4)

    return as_gate(qc)


# Bernstein-Vazirani oracle: s = 101, so f = x0 XOR x2
# Qubits: x0 x1 x2 = 0 1 2, y = 3, a = 4
def bv_oracle(clean=True):
    qc = QuantumCircuit(5)

    # Compute: a = x0 XOR x2
    qc.cx(0, 4)
    qc.cx(2, 4)

    # Use: add a into y
    qc.cx(4, 3)

    # Uncompute: same gates in reverse order
    if clean:
        qc.cx(2, 4)
        qc.cx(0, 4)

    return as_gate(qc)


# Simon oracle: s = 11, so f = x0 XOR x1
# Qubits: x0 x1 = 0 1, y = 2, a = 3
def simon_oracle(clean=True):
    qc = QuantumCircuit(4)

    # Compute: a = x0 XOR x1
    qc.cx(0, 3)
    qc.cx(1, 3)

    # Use: add a into y
    qc.cx(3, 2)

    # Uncompute: same gates in reverse order
    if clean:
        qc.cx(1, 3)
        qc.cx(0, 3)

    return as_gate(qc)

# Demo: give each gate-built oracle to its algorithm
if __name__ == "__main__":
    from bernstein_vazirani import bernstein_vazirani
    from deutsch_jozsa import deutsch_jozsa
    from simon import simon

    # With cleanup: the answers should be balanced, 101, 11
    print("Deutsch-Jozsa:     ", deutsch_jozsa(dj_oracle(), 3))
    print("Bernstein-Vazirani:", format(bernstein_vazirani(bv_oracle(), 3), "03b"))
    print("Simon:             ", format(simon(simon_oracle(), 2), "02b"))

    # Without cleanup: run 10 times and watch the answer change
    bad_oracle = bv_oracle(clean=False)
    answers = []
    for run in range(10):
        found = bernstein_vazirani(bad_oracle, 3)
        answers.append(format(found, "03b"))
    print("BV without cleanup:", answers)