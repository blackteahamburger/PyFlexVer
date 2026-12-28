# PyFlexVer comparison rules

PyFlexVer follows [FlexVer 1.1.1](https://git.sleeping.town/exa/FlexVer/src/commit/1cf8807762b9ff8f8170d6aa8bf6e51075e9d708/SPEC.md)
with a change to pre-release ordering. The comparison uses the original text
without trimming whitespace, folding case or normalizing Unicode.

## Decomposition

1. Ignore the first `+` and everything after it.
2. Split the remaining string at every transition between ASCII digits
   (`0` through `9`) and other characters.
3. Within a non-digit run, a hyphen starts a new component unless the
   current component already starts with a hyphen. A component beginning
   with a hyphen is a pre-release only if it contains at least one more
   character. A single hyphen is ordinary text.

| Version | Components used for comparison |
| --- | --- |
| `b1.7.3` | `b`, `1`, `.`, `7`, `.`, `3` |
| `1.0.0_01` | `1`, `.`, `0`, `.`, `0`, `_`, `01` |
| `1.2-beta.10+build.7` | `1`, `.`, `2`, `-beta.`, `10` |
| `1.2-1` | `1`, `.`, `2`, `-`, `1` |
| `1.2 Fix` | `1`, `.`, `2`, ` Fix` |
| `a-rc-test` | `a`, `-rc-test` |

The empty string has no components. For compatibility with the original
Python port, a nonempty string starting with `+` has one empty text
component before the metadata. Thus `+build` and `+other` compare equal,
and both sort after the empty string.

## Comparison

Compare corresponding components from left to right until a pair differs.
If all pairs compare equal, the versions are equal. When one version ends,
use an end marker in place of its next component.

1. A pre-release precedes the end marker, which precedes both ordinary text
   and numeric components. Apply this ordering even when neither version
   has ended.
2. Two numeric components compare by value. Ignore leading zeroes, compare
   the remaining lengths, then compare equal-length digit strings. This
   also works for numbers longer than Python's integer conversion limit.
3. Compare any other pair of components of equal rank by Unicode code point.
   The first differing code point decides the order. When one string is a
   prefix of the other, the shorter one sorts first.

### Why pre-releases need their own rank

`1.2-beta` sorts before `1.2`, and `1.2` sorts before `1.2 Fix`.
Comparing the two suffixes as plain text would put the space before the
hyphen and create a cycle. Ranking pre-releases first gives a consistent
result for all six permutations.

```text
1.2-beta < 1.2 < 1.2 Fix
```

### Additional examples

| Comparison | Reason |
| --- | --- |
| `1.2.01 = 1.2.1+build.7` | Leading zeroes and build metadata do not affect precedence. |
| `1.0 < 1.0.0` | The extra dot is an ordinary component. |
| `1.2 < 1.2-1` | The digit after the hyphen starts a separate component. |
| `1.2-rc2 < 1.2-rc10` | Both have the same pre-release text, followed by numbers. |
| `1.62 < 1.62.x` | The suffix `.x` is literal text. |

See the [shared test vectors](tests/test_vectors.txt) and [large-number test](tests/large.txt).
