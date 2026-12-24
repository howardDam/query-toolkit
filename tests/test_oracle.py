import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from oracle import oracle_gate, oracle_matrix


def test_matches_hand_built_matrix():
    expected = np.array([[1, 0, 0, 0],
                         [0, 0, 0, 1],
                         [0, 0, 1, 0],
                         [0, 1, 0, 0]])
    assert np.array_equal(oracle_matrix([0, 1], 1, 1), expected)


def test_applying_twice_gives_identity():
    U = oracle_matrix([3, 0, 2, 1], 2, 2)   # f(0)=3, f(1)=0, f(2)=2, f(3)=1
    assert np.array_equal(U @ U, np.eye(16))


def test_gate_in_a_circuit():
    qc = QuantumCircuit(2)
    qc.append(oracle_gate([0, 1], 1, 1), [0, 1])

    result = Statevector.from_label("01").evolve(qc)   # x=1, y=0

    assert result.equiv(Statevector.from_label("11"))  # x=1, y=1