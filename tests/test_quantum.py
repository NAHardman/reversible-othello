import numpy as np
import pytest

from reversible_othello.circuit import load_board, othello_circuit, run
from reversible_othello.classical import all_lines
from reversible_othello.quantum import superposition, wires_of


def random_superposition(n, wires):
    rng = np.random.default_rng(n)
    lines = all_lines(n)
    amplitudes = rng.normal(size=len(lines)) + 1j * rng.normal(size=len(lines))
    amplitudes /= np.linalg.norm(amplitudes)
    return superposition(dict(zip(lines, amplitudes)), wires), dict(zip(lines, amplitudes))


@pytest.mark.parametrize("n", [2, 3, 4])
def test_every_amplitude_lands_where_predicted(n):
    gates = othello_circuit(n)
    wires = wires_of(gates)
    sim, amplitudes = random_superposition(n, wires)
    sim.run(gates)

    expected = np.zeros_like(sim.state)
    for line, amplitude in amplitudes.items():
        bits = run(gates, load_board(line))     
        expected[tuple(bits[wire] for wire in wires)] = amplitude
    assert np.allclose(sim.state, expected)


@pytest.mark.parametrize("n", [2, 3, 4])
def test_running_backwards_restores_the_superposition(n):
    gates = othello_circuit(n)
    sim, _ = random_superposition(n, wires_of(gates))
    start = sim.state.copy()
    sim.run(gates)
    assert not np.allclose(sim.state, start)
    sim.run(reversed(gates))
    assert np.allclose(sim.state, start)