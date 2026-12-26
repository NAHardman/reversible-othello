import sys
from collections import defaultdict

def find_flips(n):
    gates = []

    gates.append(("CNOT", "w1", "a1"))

    for i in range(2, n + 1):
        gates.append(("TOFFOLI", f"a{i-1}", f"w{i}", f"a{i}"))

    for i in range(2, n + 1):
        gates.append(("TOFFOLI", f"a{i-1}", f"b{i}", f"c{i}"))

    gates.append(("CNOT", f"c{n}", f"g{n-1}"))
    for j in range(n - 2, 0, -1):
        gates.append(("CNOT", f"c{j+1}", f"g{j}"))
        gates.append(("CNOT", f"g{j+1}", f"g{j}"))

    for j in range(1, n):
        gates.append(("TOFFOLI", f"a{j}", f"g{j}", f"f{j}"))

    return gates


def apply_flips(n):
    gates = []

    for j in range(1, n):
        gates.append(("CNOT", f"f{j}", f"b{j}"))
        gates.append(("CNOT", f"f{j}", f"w{j}"))

    return gates


def othello_circuit(n):
    return find_flips(n) + apply_flips(n)


def tidy_circuit(n):
    finding = find_flips(n)
    working = finding[:-(n - 1)]        
    return finding + working[::-1] + apply_flips(n)


def load_board(line):
    bits = defaultdict(int)
    for i, square in enumerate(line, start=1):
        bits[f"b{i}"] = int(square == "B")
        bits[f"w{i}"] = int(square == "W")
    return bits


def run(gates, bits):
    for name, *controls, target in gates:
        if all(bits[control] for control in controls):
            bits[target] ^= 1
    return bits


def read_board(bits, n):
    squares = {(1, 0): "B", (0, 1): "W", (0, 0): "E", (1, 1): "?"}
    return "".join(squares[bits[f"b{i}"], bits[f"w{i}"]] for i in range(1, n + 1))


if __name__ == "__main__":
    line = sys.argv[1] if len(sys.argv) > 1 else "WWB"
    n = len(line)
    bits = run(othello_circuit(n), load_board(line))
    for letter, first, last in [("a", 1, n), ("c", 2, n), ("g", 1, n - 1), ("f", 1, n - 1)]:
        print("  ".join(f"{letter}{i}={bits[f'{letter}{i}']}" for i in range(first, last + 1)))
    print(line, "->", read_board(bits, n))