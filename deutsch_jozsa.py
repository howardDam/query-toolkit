# Deutsch-Jozsa algorithm
#
# Goal: decide whether a hidden function f is constant or balanced.
#   f takes n bits and returns 1 bit.
#   constant: the same output for every input
#   balanced: output 0 for half of the inputs, 1 for the other half
#   We are promised that f is one of these two.
#
# We only get f as a black-box gate U_f|x>|y> = |x>|y XOR f(x)>.
#
# Queries needed:
#   classical: up to 2^(n-1) + 1 to be certain
#   quantum:   1
#
# Reading the result: measure the x qubits.
#   all zeros     -> constant
#   anything else -> balanced
#
# n = 1 is Deutsch's algorithm.

import random
import sys

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

from oracle import oracle_gate

# Test helper function: a random constant f, so all 0s or all 1s
def constant_table(n):
    bit = random.choice([0, 1])
    return [bit] * 2 ** n

# Test helper function: a random balanced f, half 0s and half 1s in random order
def balanced_table(n):
    half = 2 ** (n - 1)
    table = [0] * half + [1] * half
    random.shuffle(table)
    return table

# Builds the circuit; qubits 0..n-1 are x, qubit n is y
def build_circuit(gate, n):
    total = gate.num_qubits
    qc = QuantumCircuit(total, n)

    # Prepare y in |->, which makes phase kickback work
    qc.x(n)
    # H on everything: x now holds all inputs at once, y becomes |->
    qc.h(range(n + 1))
    # The single query: f(x) appears as a sign (-1)^f(x) on each |x>
    qc.append(gate, range(total))
    # H on x again: the signs interfere and become a readable bit string
    qc.h(range(n))
    # Read the x qubits only
    qc.measure(range(n), range(n))

    return qc


# The algorithm: it receives only the gate and n, never the table
def deutsch_jozsa(gate, n):
    # Run the circuit once
    qc = build_circuit(gate, n)
    counts = AerSimulator().run(qc, shots=1).result().get_counts()
    bits = list(counts)[0]

    # All zeros means constant, anything else means balanced
    if bits == "0" * n:
        return "constant"
    return "balanced"


# Demo: runs only with "python deutsch_jozsa.py", not on import
if __name__ == "__main__":
    # Lets Windows print the circuit drawing
    sys.stdout.reconfigure(encoding="utf-8")

    # Referee: pick a random kind of f and build its oracle
    n = 3
    table = random.choice([constant_table, balanced_table])(n)
    gate = oracle_gate(table, n, 1)

    # Show the circuit, the algorithm's answer, then the hidden table to compare
    print(build_circuit(gate, n).draw())
    print("answer:", deutsch_jozsa(gate, n))
    print("hidden table:", table)

