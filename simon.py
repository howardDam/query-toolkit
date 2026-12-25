# Simon's algorithm
#
# Goal: find a hidden n-bit string s.
#   f takes n bits and returns m bits.
#   f(x) = f(y) exactly when y = x or y = x XOR s.
#   s = 00..0 means every input has its own output.
#
# We only get f as a black-box gate U_f.
#
# Queries needed:
#   classical: about 2^(n/2)
#   quantum:   about n
#
# Reading the result: each run gives a random z with z.s = 0 (mod 2).
# Cross out every nonzero string that disagrees with some z.
#   one string left -> that is s
#   none left       -> s = 00..0
import random

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

from oracle import oracle_gate  

# Test helper: random f where x and x XOR s share an output
def simon_table(s, n, m):
    outputs = list(range(2 ** m))
    random.shuffle(outputs)

    table = [None] * 2 ** n              # None = not filled yet
    for x in range(2 ** n):
        if table[x] is None:
            value = outputs.pop()        # an output not used before
            table[x] = value
            table[x ^ s] = value         # its partner gets the same one
    return table

# Builds the circuit; first n qubits are x, the other m are y
def build_simon_circuit(gate, n):
    total = gate.num_qubits              # n + m
    qc = QuantumCircuit(total, n)

    # H on x only; y stays 0
    qc.h(range(n))
    # One query
    qc.append(gate, range(total))
    # H on x again
    qc.h(range(n))
    # Read the x qubits
    qc.measure(range(n), range(n))

    return qc

# z.s mod 2: count the bits that are 1 in both
def dot(z, s):
    return bin(z & s).count("1") % 2

# The algorithm: it receives only the gate and n, never s
def simon(gate, n):
    qc = build_simon_circuit(gate, n)
    simulator = AerSimulator()

    # At the start every nonzero string could be s
    candidates = list(range(1, 2 ** n))

    # n + 20 queries: the chance of a wrong answer is below 1 in a million
    for run in range(n + 20):
        # One run = one query, gives one z
        counts = simulator.run(qc, shots=1).result().get_counts()
        z = int(list(counts)[0], 2)

        # Keep only the candidates that agree with this z
        survivors = []
        for c in candidates:
            if dot(z, c) == 0:
                survivors.append(c)
        candidates = survivors

    # Nothing survived, so s is all zeros
    if len(candidates) == 0:
        return 0
    return candidates[0]


# Demo: runs only when this file is run directly
if __name__ == "__main__":
    n = 3
    m = 3
    s = random.randrange(2 ** n)         # may be zero
    gate = oracle_gate(simon_table(s, n, m), n, m)

    found = simon(gate, n)
    print(build_simon_circuit(gate, n).draw())
    print("found: ", format(found, f"0{n}b"))
    print("hidden:", format(s, f"0{n}b"))