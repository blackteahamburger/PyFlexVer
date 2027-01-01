"""Regression tests for both public comparison APIs."""

from itertools import permutations
from pathlib import Path

import pytest

from pyflexver import FlexVer, compare


def _vectors() -> list[tuple[str, str, str]]:
    cases: list[tuple[str, str, str]] = []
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
    """Check pre-release ordering for all six permutations."""
    expected = ["1.2-beta", "1.2", "1.2 Fix"]
    for versions in permutations(expected):
        assert sorted(versions, key=FlexVer) == expected


def test_public_api() -> None:
    """Keep keyword arguments and the exact spelling of a version."""
    original = "v1.002+author's build"
    version = FlexVer(version=original)
    assert str(version) == original
    assert repr(version) == f"FlexVer({original!r})"
    assert compare(a=original, b="v1.2") == 0
    assert version.compare(other=FlexVer("v1.2")) == 0
    assert version <= FlexVer("v1.2") <= version


def test_unsupported_comparison() -> None:
    """Check that a version and a plain string compare unequal and cannot be ordered."""
    version = FlexVer("1")
    assert version != "1"
    with pytest.raises(TypeError):
        _ = version < "1"


def test_ascii_digits_only() -> None:
    """Treat a non-ASCII digit as text in a pre-release suffix."""
    assert FlexVer("1.2-٢") < FlexVer("1.2") < FlexVer("1.2-2")


def test_long_numbers() -> None:
    """Compare digit runs longer than Python's default integer conversion limit."""
    assert FlexVer("9" * 5000) < FlexVer("1" + "0" * 5000)
    assert FlexVer("0" * 5000 + "1") == FlexVer("1")


def test_appendix_only() -> None:
    """Preserve the Python port's distinction between missing and empty text."""
    assert FlexVer("") < FlexVer("+build") == FlexVer("+other")
