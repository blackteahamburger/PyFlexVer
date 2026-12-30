# PyFlexVer

PyFlexVer compares and sorts free-form version strings, including versions with
more than three numeric parts, pre-release labels and informal suffixes.
It requires Python 3.12 or later and has no runtime dependencies.

## Installation

```sh
python -m pip install pyflexver
```

To install from a local checkout, run `python -m pip install .` instead.
The import name is `pyflexver`, so it can coexist with the original `flexver`.

## Usage

```python
from pyflexver import FlexVer, compare

versions = ["1.2 Fix", "1.10", "1.2", "1.2-beta"]
assert sorted(versions, key=FlexVer) == ["1.2-beta", "1.2", "1.2 Fix", "1.10"]

assert compare("1.2.3.10", "1.2.3.9") > 0
assert FlexVer("1.02+build.4") == FlexVer("1.2")
assert str(FlexVer("1.02+build.4")) == "1.02+build.4"
```

Use `FlexVer` as a sort key to parse each version once. For one-off comparisons,
`compare(a, b)` returns a negative integer, zero or a positive integer.
`FlexVer(a).compare(FlexVer(b))` gives the same result.

Numeric parts compare by value, while text is case-sensitive. The first `+`
starts build metadata, which is ignored for comparison. A suffix such as
`-beta` sorts before the corresponding release. A lone hyphen is ordinary
text, so `1.2-1` sorts **after** `1.2`. This differs from SemVer.
See the [comparison rules](https://github.com/blackteahamburger/PyFlexVer/blob/main/SPEC.md)
and [test cases](https://github.com/blackteahamburger/PyFlexVer/blob/main/tests/test_vectors.txt).

## Development

With [uv](https://docs.astral.sh/uv/) installed, run the following commands
from the project root.

```sh
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright src tests
uv run --locked pyright --verifytypes pyflexver
uv build
```

The lockfile pins the development tools used by contributors and CI.

## Origins and license

PyFlexVer is independently maintained. It builds on
[FlexVer](https://git.sleeping.town/exa/FlexVer) by Una Thompson and the
[original Python port](https://git.sleeping.town/exa/FlexVer/pulls/22) by
ENDERZOMBI102. It includes the [ordering fix proposed upstream](https://git.sleeping.town/exa/FlexVer/pulls/24).
The code and test vectors are distributed under
[CC0 1.0](https://github.com/blackteahamburger/PyFlexVer/blob/main/LICENSE).
