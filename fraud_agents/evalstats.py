"""How much a score on a finite set of cases can be trusted.

- wilson: 95% interval of a proportion (k of n right). Unlike the normal approximation it stays
  inside [0, 1] and behaves at 0 and n, which matters at the small counts of a case type.
- mcnemar: exact two-sided test of two systems scored on the same cases. Only the cases where
  they disagree carry information; under "no difference" each disagreement is a coin flip.
"""

from __future__ import annotations

import math

Z95 = 1.959963984540054


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """95% Wilson score interval for k successes in n trials."""
    if n <= 0 or not 0 <= k <= n:
        raise ValueError(f"need 0 <= k <= n and n > 0, got k={k}, n={n}")
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def mcnemar(a: list[bool], b: list[bool]) -> dict[str, float | int]:
    """Exact McNemar test of paired results a and b (same cases, same order)."""
    if len(a) != len(b):
        raise ValueError("paired results must have the same length")
    only_a = sum(x and not y for x, y in zip(a, b, strict=True))
    only_b = sum(y and not x for x, y in zip(a, b, strict=True))
    n = only_a + only_b
    if n == 0:
        p = 1.0
    else:
        tail = sum(math.comb(n, i) for i in range(min(only_a, only_b) + 1)) / 2**n
        p = min(1.0, 2 * tail)
    return {"only_first_right": only_a, "only_second_right": only_b, "p_value": round(p, 4)}


def describe(exc: BaseException) -> str:
    """Name the exception that actually failed. The MCP client runs inside an anyio TaskGroup, so a
    failure arrives as "ExceptionGroup: unhandled errors in a TaskGroup" (eval run 6, c91), which
    says nothing; unwrap to the first leaf."""
    while isinstance(exc, BaseExceptionGroup) and exc.exceptions:
        exc = exc.exceptions[0]
    return f"{type(exc).__name__}: {exc}"
