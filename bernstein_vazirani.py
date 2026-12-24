# Bernstein-Vazirani algorithm
#
# Goal: find a hidden n-bit string s.
#   f(x) = s.x mod 2 = (s0*x0 + s1*x1 + ...) mod 2
#
# We only get f as a black-box gate U_f.
#
# Queries needed:
#   classical: n (one bit of s per query)
#   quantum:   1
#
# Reading the result: the measured x qubits spell s.
import random

from qiskit_aer import AerSimulator

from deutsch_jozsa import build_circuit
from oracle import oracle_gate


# Test helper: truth table of f(x) = s.x mod 2
def bv_table(s, n):
    table = []
    for x in range(2 ** n):
        common = s & x                            # bits that are 1 in both s and x
        table.append(bin(common).count("1") % 2)  # odd count -> 1, even -> 0
    return table


# The algorithm: it receives only the gate and n, never s
def bernstein_vazirani(gate, n):
    # Run the circuit once
    qc = build_circuit(gate, n)
    counts = AerSimulator().run(qc, shots=1).result().get_counts()
    bits = list(counts)[0]

    # Turn the bit string, e.g. "101", into the number 5
    return int(bits, 2)


# Demo: runs only when this file is run directly
if __name__ == "__main__":
    # Referee: pick a hidden s and build its oracle
    n = 4
    s = random.randrange(2 ** n)
    gate = oracle_gate(bv_table(s, n), n, 1)

    # Compare the algorithm's answer with the hidden s
    found = bernstein_vazirani(gate, n)
    print(build_circuit(gate, n).draw())
    print("found: ", format(found, f"0{n}b"))
    print("hidden:", format(s, f"0{n}b"))