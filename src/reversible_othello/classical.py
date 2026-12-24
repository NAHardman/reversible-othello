import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

SYMBOLS = {"B": "⚫", "W": "⚪", "E": "➖"}

def count_flips(line):
    k = 0
    while k < len(line) and line[k] == "W":
        k += 1

    has_cap = k < len(line) and line[k] == "B"
    return k if has_cap else 0


def flip_in_place(line):
    k = count_flips(line)
    return "B" * k + line[k:]


def all_lines(n):
    return ["".join(squares) for squares in product("BWE", repeat=n)]


def draw(line):
    return "".join(SYMBOLS[square] for square in line)


def picture(n):
    rows = [f"BEFORE AND AFTER ({n} squares, Black plays just to the left)", ""]
    sources = defaultdict(list)     
    for line in all_lines(n):
        result = flip_in_place(line)
        sources[result].append(line)
        rows.append(f"{draw(line)}  ->  {draw(result) if count_flips(line) else 'no flip'}")

    rows += ["", "SAME RESULT FROM DIFFERENT BOARDS (so the move can't be undone)", ""]
    for result, lines in sources.items():
        if len(lines) > 1:
            rows.append(f"{draw(result)}  <-  " + "  or  ".join(map(draw, lines)))

    rows += ["", f"{3**n} boards in, {len(sources)} different boards out"]
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    path = Path(__file__).resolve().parent / "classical_results" / f"boards_n{n}.out"
    path.parent.mkdir(exist_ok=True)
    path.write_text(picture(n), encoding="utf-8")
    print(picture(n))
    print("Saved to", path)