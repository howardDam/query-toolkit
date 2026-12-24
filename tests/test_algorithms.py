import pytest

from deutsch_jozsa import balanced_table, constant_table, deutsch_jozsa
from oracle import oracle_gate


@pytest.mark.parametrize("table, expected", [
    ([0, 0], "constant"),
    ([0, 1], "balanced"),
    ([1, 0], "balanced"),
    ([1, 1], "constant"),
])
def test_deutsch(table, expected):
    assert deutsch_jozsa(oracle_gate(table, 1, 1), 1) == expected


@pytest.mark.parametrize("n", [2, 3, 4])
def test_deutsch_jozsa_random(n):
    for _ in range(10):               # 10 random functions of each kind
        assert deutsch_jozsa(oracle_gate(constant_table(n), n, 1), n) == "constant"
        assert deutsch_jozsa(oracle_gate(balanced_table(n), n, 1), n) == "balanced"