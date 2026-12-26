import numpy as np
import pytest

from reversible_othello.resources import EXPECTED, count, depth, split_toffoli
from reversible_othello.simulator import Simulator


@pytest.mark.parametrize("n", range(2, 21))
def test_counts_match_the_formulas(n):
    costs = count(n)
    for name, formula in EXPECTED.items():
        assert costs[name] == formula(n), name
    assert costs["T gates"] == 7 * costs["Toffolis"]


def test_split_toffoli_does_the_same_as_a_toffoli():
    rng = np.random.default_rng(0)
    start = rng.normal(size=(2, 2, 2)) + 1j * rng.normal(size=(2, 2, 2))
    whole, split = Simulator("abt"), Simulator("abt")
    whole.state, split.state = start.copy(), start.copy()
    whole.run([("TOFFOLI", "a", "b", "t")])
    split.run(split_toffoli("a", "b", "t"))
    assert np.allclose(whole.state, split.state)


def test_depth_counts_layers():
    assert depth([("CNOT", "a", "b"), ("CNOT", "c", "d")]) == 1     
    assert depth([("CNOT", "a", "b"), ("CNOT", "b", "c")]) == 2     