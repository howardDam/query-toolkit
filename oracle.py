import numpy as np
from qiskit.circuit.library import UnitaryGate


def oracle_matrix(table, n, m):
    size = 2 ** (n + m)
    matrix = np.zeros((size, size), dtype=int)

    for number in range(size):
        x = number % 2 ** n
        y = number // 2 ** n
        new_y = y ^ table[x]
        new_number = x + new_y * 2 ** n
        matrix[new_number, number] = 1

    return matrix


def oracle_gate(table, n, m):
    return UnitaryGate(oracle_matrix(table, n, m), label="U_f")


if __name__ == "__main__":
    print(oracle_matrix([0, 1], 1, 1))