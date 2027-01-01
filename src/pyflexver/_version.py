"""Compare free-form version strings using FlexVer's component ordering."""

from __future__ import annotations

import re
from functools import total_ordering
from itertools import zip_longest
from string import digits
from typing import NamedTuple, override

# ASCII digits, ordinary text, or a hyphen and all following non-digits.
_COMPONENTS = re.compile(r"[0-9]+|[^0-9-]+|-[^0-9]*")


class _Component(NamedTuple):
    """One run of version text and its rank relative to the end marker."""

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

        return (a > b) - (a < b)


# Pre-release (-1) < end of version (0) < ordinary component (1).
_END = _Component("", 0)


def _component(text: str) -> _Component:
    prerelease = len(text) > 1 and text.startswith("-")
    return _Component(text, -1 if prerelease else 1)


def _decompose(version: str) -> tuple[_Component, ...]:
    """Return the components that determine precedence, excluding build metadata."""
    if not version:
        return ()
    # A version starting with "+" has one empty text component.
    parts = _COMPONENTS.findall(version.partition("+")[0]) or [""]
    return tuple(map(_component, parts))


@total_ordering
class FlexVer:
    """A version that retains its original spelling and compares by component.

    Use ``sorted(versions, key=FlexVer)`` to parse each string once.
    Runs of ASCII digits compare by value. Text is case-sensitive, and
    comparison ignores build metadata starting at the first ``+``.
    Versions with equal precedence can have different spellings.

    Examples:
        >>> version = FlexVer("1.02+build.4")
        >>> version == FlexVer("1.2")
        True
        >>> str(version)
        '1.02+build.4'
        >>> FlexVer("1.2-beta") < FlexVer("1.2") < FlexVer("1.2-1")
        True
    """

    __slots__ = ("_components", "_original")
    __hash__: None = None  # type: ignore[assignment]

    def __init__(self, version: str) -> None:
        """Parse a version and keep the original text for display.

        Args:
            version: The version string. Case and whitespace before the first
                ``+`` are significant.
        """
        super().__init__()
        self._original = version
        self._components = _decompose(version)

    def compare(self, other: FlexVer) -> int:
        """Compare this version with another parsed version.

        Args:
            other: The parsed version to compare against.

        Returns:
            A negative integer if this version sorts before ``other``, zero for
            equal precedence, or a positive integer if it sorts after ``other``.
            Only the sign matters.
        """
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

    @override
    def __eq__(self, other: object) -> bool:
        """Return whether the two versions have equal precedence."""
        if not isinstance(other, FlexVer):
            return NotImplemented
        return self.compare(other) == 0

    @override
    def __str__(self) -> str:
        """Return the original version string, including any build metadata."""
        return self._original

    @override
    def __repr__(self) -> str:
        """Return a Python expression for this version."""
        return f"FlexVer({self._original!r})"


def compare(a: str, b: str) -> int:
    """Compare two version strings using FlexVer ordering.

    Use this function for a single comparison. For sorting, use
    ``sorted(versions, key=FlexVer)`` to avoid parsing strings repeatedly.

    A string starting with ``+`` has one empty text component before the
    build metadata. It sorts after the empty string, which has no components.

    Args:
        a: The left-hand version string.
        b: The right-hand version string.

    Returns:
        A negative integer if ``a`` sorts before ``b``, zero for equal precedence,
        or a positive integer if ``a`` sorts after ``b``. Only the sign matters.

    Examples:
        >>> compare("1.9", "1.10") < 0
        True
        >>> compare("+build", "+other")
        0
        >>> compare("", "+build") < 0
        True
    """
    return FlexVer(a).compare(FlexVer(b))
