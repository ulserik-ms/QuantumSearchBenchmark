"""
Phase 3 — Classical linear search baseline.

For a fair comparison with Grover's algorithm we use the *oracle query model*:
each check of whether a number is the target counts as one oracle call.

Classical linear search on an unsorted list of N items requires:
    Best case   1       query
    Average     (N+1)/2 queries
    Worst case  N       queries

Grover's algorithm requires only ≈ (π/4)√N oracle calls regardless of where
the target sits, providing a quadratic speedup over the classical average.
"""


def is_perfect(n: int) -> bool:
    """
    Return True if n is a perfect number.

    A perfect number equals the sum of its proper positive divisors.
    Examples: 6 (1+2+3), 28 (1+2+4+7+14), 496.
    """
    if n < 2:
        return False
    return sum(d for d in range(1, n) if n % d == 0) == n


def linear_search(search_space: list[int]) -> tuple[int | None, int]:
    """
    Search for the first perfect number in *search_space* using linear scan.

    Args:
        search_space: Ordered list of integers to search.

    Returns:
        (found, queries): The perfect number found (or None) and the number
        of oracle calls made.
    """
    for queries, candidate in enumerate(search_space, start=1):
        if is_perfect(candidate):
            return candidate, queries
    return None, len(search_space)


def expected_classical_queries(N: int) -> float:
    """
    Expected oracle calls for a uniformly random linear search over N items.

    Assumes exactly one marked item exists at a uniformly random position.
    """
    return (N + 1) / 2
