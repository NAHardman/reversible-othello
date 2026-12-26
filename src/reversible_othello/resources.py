from pathlib import Path

import matplotlib.pyplot as plt

from reversible_othello.circuit import othello_circuit
from reversible_othello.quantum import wires_of

EXPECTED = {
    "qubits": lambda n: 6 * n - 3,
    "CNOTs": lambda n: 4 * n - 4,
    "Toffolis": lambda n: 3 * (n - 1),
}


def split_toffoli(a, b, t):
    return [
        ("H", t), ("CNOT", b, t), ("TDG", t), ("CNOT", a, t), ("T", t),
        ("CNOT", b, t), ("TDG", t), ("CNOT", a, t), ("T", b), ("T", t),
        ("H", t), ("CNOT", a, b), ("T", a), ("TDG", b), ("CNOT", a, b),
    ]


def split_toffolis(gates):
    result = []
    for name, *wires in gates:
        result += split_toffoli(*wires) if name == "TOFFOLI" else [(name, *wires)]
    return result


def depth(gates):
    layer = {}                    
    for _, *wires in gates:
        this_layer = 1 + max(layer.get(wire, 0) for wire in wires)
        for wire in wires:
            layer[wire] = this_layer
    return max(layer.values())


def count(n):
    gates = othello_circuit(n)
    names = [gate[0] for gate in gates]
    small = split_toffolis(gates)
    small_names = [gate[0] for gate in small]
    return {
        "qubits": len(wires_of(gates)),
        "CNOTs": names.count("CNOT"),
        "Toffolis": names.count("TOFFOLI"),
        "depth": depth(gates),
        "T gates": small_names.count("T") + small_names.count("TDG"),
        "all gates after splitting": len(small),
    }


def plot(sizes, path):
    colours = {"qubits": "#257de0", "CNOTs": "#f47230", "Toffolis": "#00b894"}
    formulas = {"qubits": "6n − 3", "CNOTs": "4n − 4", "Toffolis": "3(n − 1)"}
    counts = [count(n) for n in sizes]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    for name, colour in colours.items():
        ax.plot(sizes, [EXPECTED[name](n) for n in sizes], color=colour, linewidth=2)
        ax.plot(sizes, [c[name] for c in counts], "o", color=colour, markersize=8,
                markeredgecolor="white")
        ax.annotate(f"{name}: {formulas[name]}", (sizes[-1], counts[-1][name]),
                    xytext=(10, 0), textcoords="offset points", va="center")

    ax.set_title("Cost of one reversible Othello move along a line", loc="left")
    ax.set_xlabel("Squares in the line, n   (dots: counted, lines: formula)")
    ax.set_ylabel("Number needed")
    ax.set_xticks(list(sizes))
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color="#e6e6e6")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=200, bbox_inches="tight")


if __name__ == "__main__":
    sizes = range(2, 11)
    headings = list(count(2))
    print("   n  " + "  ".join(headings))
    for n in sizes:
        costs = count(n)
        print(f"{n:4}  " + "  ".join(f"{costs[h]:{len(h)}}" for h in headings))

    folder = Path(__file__).resolve().parent / "resource_results"
    folder.mkdir(exist_ok=True)
    plot(sizes, folder / "costs.png")
    print("\nSaved plot to", folder / "costs.png")