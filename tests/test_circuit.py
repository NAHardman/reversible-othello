import pytest

from reversible_othello.circuit import load_board, othello_circuit, read_board, run
from reversible_othello.classical import all_lines, flip_in_place


@pytest.mark.parametrize("n", range(2, 9))
def test_matches_classical_rule_on_every_board(n):
    gates = othello_circuit(n)
    for line in all_lines(n):
        bits = run(gates, load_board(line))
        assert read_board(bits, n) == flip_in_place(line), f"wrong on {line}"


@pytest.mark.parametrize("n", range(2, 9))
def test_running_backwards_undoes_the_move(n):
    gates = othello_circuit(n)
    for line in all_lines(n):
        start = load_board(line)
        bits = run(gates, start.copy())
        run(reversed(gates), bits)
        changed = [name for name in bits if bits[name] != start[name]]
        assert not changed, f"{line}: {changed} not restored"