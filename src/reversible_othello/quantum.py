import sys

import numpy as np

from reversible_othello.circuit import load_board, othello_circuit, read_board
from reversible_othello.classical import all_lines, draw
from reversible_othello.simulator import Simulator


def wires_of(gates):
    return list(dict.fromkeys(wire for _, *wires in gates for wire in wires))


def superposition(amplitudes, wires):
    sim = Simulator(wires)
    sim.state[...] = 0
    for line, amplitude in amplitudes.items():
        bits = load_board(line)
        sim.state[tuple(bits[wire] for wire in wires)] = amplitude
    return sim


def boards_present(sim):
    found = []
    for index in np.argwhere(sim.state):
        bits = {wire: int(index[k]) for wire, k in sim.axis.items()}
        found.append((bits, sim.state[tuple(index)]))
    return found


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    gates = othello_circuit(n)
    lines = all_lines(n)

    sim = superposition({line: 1 / np.sqrt(len(lines)) for line in lines}, wires_of(gates))
    sim.run(gates)              

    print(f"{len(lines)} boards in superposition, {sim.state.ndim} qubits, one run\n")
    print("board after, flip flags, probability")
    for bits, amplitude in boards_present(sim):
        flags = "".join(str(bits[f"f{j}"]) for j in range(1, n))
        print(f"{draw(read_board(bits, n))}   {flags}   {abs(amplitude) ** 2:.3f}")