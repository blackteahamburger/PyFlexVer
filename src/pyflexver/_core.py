"""Compare free-form version strings using FlexVer's component ordering."""

from __future__ import annotations

from functools import total_ordering
from itertools import zip_longest
from string import digits
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator


class _Component(NamedTuple):
    text: str
    rank: int

    def compare(self, other: _Component) -> int:
        if self.rank != other.rank:
            return self.rank - other.rank

        a, b = self.text, other.text
        if a == b:
            return 0

        # Each run is either entirely ASCII digits or entirely non-digits.
        if a and b and a[0] in digits and b[0] in digits:
            a, b = a.lstrip("0"), b.lstrip("0")
            if len(a) != len(b):
                return len(a) - len(b)

        for left, right in zip(a, b, strict=False):
            if left != right:
                return ord(left) - ord(right)
        return len(a) - len(b)


# Pre-release (-1) < end of version (0) < ordinary component (1).
_END = _Component("", 0)


def _component(text: str) -> _Component:
    prerelease = len(text) > 1 and text.startswith("-")
    return _Component(text, -1 if prerelease else 1)


def _decompose(version: str) -> Iterator[_Component]:
    # Split at digit boundaries and at the start of a hyphenated suffix.
    if not version:
        return

    version = version.partition("+")[0]
    start = 0
    for index in range(1, len(version)):
        first, current = version[start], version[index]
        digit_boundary = (first in digits) != (current in digits)
        if digit_boundary or (current == "-" and first != "-"):
            yield _component(version[start:index])
            start = index
    yield _component(version[start:])


@total_ordering
class FlexVer:
    """A version that retains its original spelling and compares by component.

    Use as a sorting key to parse each string once, e.g.
    ``sorted(versions, key=FlexVer)``.
    """

    __slots__ = ("_components", "_original")
    __hash__ = None  # type: ignore[assignment]

    def __init__(self, version: str) -> None:
        """Parse the version once and keep the original for display."""
        self._original = version
        self._components = tuple(_decompose(version))

    def compare(self, other: FlexVer) -> int:
        """Return a negative, zero or positive integer for less, equal or greater."""
        for left, right in zip_longest(
            self._components, other._components, fillvalue=_END
        ):
            result = left.compare(right)
            if result:
                return result
        return 0

    def __lt__(self, other: object) -> bool:
        """Return whether this version precedes the other version."""
        if not isinstance(other, FlexVer):
            return NotImplemented
        return self.compare(other) < 0

    def __eq__(self, other: object) -> bool:
        """Return whether the two versions have equal precedence."""
        if not isinstance(other, FlexVer):
            return NotImplemented
        return self.compare(other) == 0

    def __str__(self) -> str:
        """Return the original version string, including any build metadata."""
        return self._original

    def __repr__(self) -> str:
        """Return a Python expression for this version."""
        return f"FlexVer({self._original!r})"


def compare(a: str, b: str) -> int:
    """Compare two version strings.

    Returns:
        A negative integer if a < b, zero if a == b, or a positive integer
        if a > b. Only the sign of the result is significant.
    """
    return FlexVer(a).compare(FlexVer(b))
