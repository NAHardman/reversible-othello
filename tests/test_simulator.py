from itertools import product

import numpy as np
import pytest

from reversible_othello.simulator import MATRICES, Simulator


def test_h_twice_returns_to_zero():
    sim = Simulator(["q"])
    sim.run([("H", "q"), ("H", "q")])
    assert np.allclose(sim.state, [1, 0])


def test_hzh_acts_as_x():
    sim = Simulator(["q"])
    sim.run([("H", "q"), ("Z", "q"), ("H", "q")])
    assert np.allclose(sim.state, [0, 1])


def test_bell_state():
    sim = Simulator(["x", "y"])
    sim.run([("H", "x"), ("CNOT", "x", "y")])
    assert np.allclose(sim.state.ravel(), np.array([1, 0, 0, 1]) / np.sqrt(2))


@pytest.mark.parametrize("a, b, t", list(product([0, 1], repeat=3)))
def test_toffoli_truth_table(a, b, t):
    sim = Simulator(["a", "b", "t"])
    sim.run([("X", wire) for wire, bit in zip("abt", (a, b, t)) if bit])
    sim.run([("TOFFOLI", "a", "b", "t")])
    assert sim.state[a, b, t ^ (a & b)] == 1


def full_matrix(gate, n):
    """Build a gate's whole 2^n x 2^n matrix, the slow but simple way."""
    name, *wires = gate
    if name in MATRICES:
        result = np.eye(1)
        for k in range(n):
            result = np.kron(result, MATRICES[name] if k == wires[0] else np.eye(2))
        return result

    *controls, target = wires
    result = np.zeros((2**n, 2**n))
    for column, bits in enumerate(product([0, 1], repeat=n)):
        bits = list(bits)
        if all(bits[control] for control in controls):
            bits[target] ^= 1
        row = int("".join(map(str, bits)), 2)
        result[row, column] = 1
    return result


@pytest.mark.parametrize("seed", range(10))
def test_random_circuits_match_full_matrices(seed):
    rng = np.random.default_rng(seed)
    n = 4
    number_of_wires = {"H": 1, "X": 1, "Z": 1, "CNOT": 2, "TOFFOLI": 3}

    sim = Simulator(range(n))
    slow = np.eye(2**n)[0]
    for _ in range(30):
        name = str(rng.choice(list(number_of_wires)))
        wires = rng.choice(n, size=number_of_wires[name], replace=False)
        gate = (name, *map(int, wires))
        sim.run([gate])
        slow = full_matrix(gate, n) @ slow

    assert np.allclose(sim.state.ravel(), slow)
    assert np.isclose(sim.probabilities().sum(), 1)


def test_measuring_a_bell_state():
    rng = np.random.default_rng(0)
    ones = 0
    for _ in range(2000):
        sim = Simulator(["x", "y"])
        sim.run([("H", "x"), ("CNOT", "x", "y")])
        seen = sim.measure(rng)
        assert seen["x"] == seen["y"]            # always agree
        assert sim.measure(rng) == seen          # collapsed, so no change
        ones += seen["x"]
    assert abs(ones - 1000) < 150                # about half are 1
