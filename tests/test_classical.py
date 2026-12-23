import pytest

from reversible_othello.classical import flip_in_place


@pytest.mark.parametrize("line, expected", [
    ("WWB", "BBB"), ("WBW", "BBW"), ("WBB", "BBB"),   # something flips
    ("WWE", "WWE"), ("WWW", "WWW"), ("BWW", "BWW"),   # nothing flips
    ("EWB", "EWB"), ("BBB", "BBB"),
])
def test_hand_examples(line, expected):
    assert flip_in_place(line) == expected
