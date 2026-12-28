"""Regression tests for both public comparison APIs."""

from itertools import permutations
from pathlib import Path

import pytest

from pyflexver import FlexVer, compare


def _vectors() -> list[tuple[str, str, str]]:
    cases = []
    for filename in ("test_vectors.txt", "large.txt"):
        path = Path(__file__).with_name(filename)
        for line in path.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#"):
                # Empty fields represent empty versions. Preserve the spaces.
                left, operator, right = line.split(" ")
                cases.append((left, operator, right))
    return cases


@pytest.mark.parametrize(("a", "operator", "b"), _vectors())
def test_vectors(a: str, operator: str, b: str) -> None:
    """Check the shared FlexVer examples in both directions."""
    expected = {"<": -1, "=": 0, ">": 1}[operator]
    left, right = FlexVer(a), FlexVer(b)
    result = compare(a, b)
    assert (result > 0) - (result < 0) == expected
    assert compare(b, a) == -result
    assert left.compare(right) == result
    assert right.compare(left) == -result
    assert (left < right) == (expected < 0)
    assert (left == right) == (expected == 0)
    assert (left > right) == (expected > 0)


def test_prerelease_order() -> None:
    """Sorting must be independent of the input order."""
    expected = ["1.2-beta", "1.2", "1.2 Fix"]
    for versions in permutations(expected):
        assert sorted(versions, key=FlexVer) == expected
