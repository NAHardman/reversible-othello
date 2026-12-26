from collections import Counter
from math import ceil, log2
from pathlib import Path

import matplotlib.pyplot as plt

from reversible_othello.circuit import load_board, othello_circuit, run, tidy_circuit
from reversible_othello.classical import all_lines, flip_in_place


def leftover_qubits(circuit, n):
    gates = circuit(n)
    used = set()
    for line in all_lines(n):
        bits = run(gates, load_board(line))
        used |= {name for name in bits if name[0] in "acgf" and bits[name]}
    return len(used)


def fewest_possible(n):
    results = Counter(flip_in_place(line) for line in all_lines(n))
    return ceil(log2(max(results.values())))


def toffolis(circuit, n):
    return sum(gate[0] == "TOFFOLI" for gate in circuit(n))


def draw_lines(ax, sizes, lines, title):
    for name, values, colour in lines:
        ax.plot(sizes, values, "o-", color=colour, linewidth=2, markersize=8,
                markeredgecolor="white")
        ax.annotate(name, (sizes[-1], values[-1]), xytext=(10, 0),
                    textcoords="offset points", va="center")
    ax.set_title(title, loc="left")
    ax.set_xlabel("Squares in the line, n")
    ax.set_xticks(list(sizes))
    ax.set_ylim(0, 38)
    ax.grid(axis="y", color="#e6e6e6")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)


if __name__ == "__main__":
    sizes = range(2, 9)
    left_original = [leftover_qubits(othello_circuit, n) for n in sizes]
    left_tidy = [leftover_qubits(tidy_circuit, n) for n in sizes]
    left_minimum = [fewest_possible(n) for n in sizes]
    toffoli_original = [toffolis(othello_circuit, n) for n in sizes]
    toffoli_tidy = [toffolis(tidy_circuit, n) for n in sizes]

    print("       leftover qubits              Toffolis")
    print("   n   original  tidied  possible   original  tidied")
    for row in zip(sizes, left_original, left_tidy, left_minimum,
                   toffoli_original, toffoli_tidy):
        print("{:4}   {:8}  {:6}  {:8}   {:8}  {:6}".format(*row))

    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.5))
    draw_lines(left, sizes, [
        ("Original", left_original, "#257de0"),
        ("Tidied", left_tidy, "#f47230"),
        ("Fewest possible", left_minimum, "#00b894"),
    ], "Qubits left holding old values")
    draw_lines(right, sizes, [
        ("Original", toffoli_original, "#257de0"),
        ("Tidied", toffoli_tidy, "#f47230"),
    ], "Toffoli gates used")
    fig.subplots_adjust(wspace=0.45)

    folder = Path(__file__).resolve().parent / "resource_results"
    folder.mkdir(exist_ok=True)
    fig.savefig(folder / "tradeoff.png", dpi=200, bbox_inches="tight")
    print("\nSaved plot to", folder / "tradeoff.png")