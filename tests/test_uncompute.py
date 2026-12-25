# Tests for uncompute.py
#
# Goal: each gate-built oracle must act like the table oracle when the
# scratch qubit a starts at 0, and must give a back as 0.

# Imports
import numpy as np
import pytest

from oracle import oracle_matrix
from uncompute import bv_oracle, dj_oracle, simon_oracle


# Run the test once per oracle: (oracle, its truth table, number of input bits)
@pytest.mark.parametrize("make_oracle, table, n", [
    (dj_oracle, [0, 0, 0, 1, 1, 1, 1, 0], 3),
    (bv_oracle, [0, 1, 0, 1, 1, 0, 1, 0], 3),
    (simon_oracle, [0, 1, 1, 0], 2),
])
def test_matches_table_oracle(make_oracle, table, n):
    # Size of the x and y part, without a
    size = 2 ** (n + 1)
    # Keep the block where a is 0 before and after
    block = make_oracle().to_matrix()[:size, :size]
    # It must equal the matrix built from the truth table
    assert np.allclose(block, oracle_matrix(table, n, 1))