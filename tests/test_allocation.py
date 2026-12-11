"""Tests for allocate().

Rounding rule (Sophia's design decision, matching common fund-admin practice):
round every LP's share DOWN to the cent, then give the whole leftover
(the rounding plug) to the LP with the largest commitment.
If several LPs tie for the largest commitment, the first one in the list gets it.
"""

import random
from fractions import Fraction

import pytest

from fund_doc_reconciler.allocation import allocate


def test_even_split_needs_no_rounding():
    assert allocate(1000, [100, 300, 600]) == [100, 300, 600]


def test_shares_add_up_to_total():
    shares = allocate(100_000_000, [1, 1, 1])  # $1,000,000.00 three ways
    assert sum(shares) == 100_000_000


def test_leftover_goes_to_largest_lp():
    # exact shares: 1.67, 3.33, 5.00 -> rounded down: 1, 3, 5 -> 1 cent left
    # the LP with the largest commitment (weight 3) takes the whole leftover
    assert allocate(10, [1, 2, 3]) == [1, 3, 6]


def test_tie_for_largest_goes_to_first_lp():
    assert allocate(100_000_000, [1, 1, 1]) == [33_333_334, 33_333_333, 33_333_333]
    assert allocate(10, [1, 1, 1]) == [4, 3, 3]
    # exact shares: 4.29, 1.43, 4.29 -> 4, 1, 4 -> 1 cent left -> first of the two largest
    assert allocate(10, [3, 1, 3]) == [5, 1, 4]


def test_zero_total():
    assert allocate(0, [5, 5]) == [0, 0]


def test_negative_total_is_mirror_of_positive():
    assert allocate(-10, [1, 1, 1]) == [-4, -3, -3]
    assert allocate(-10, [1, 2, 3]) == [-1, -3, -6]


def test_lp_with_zero_weight_gets_nothing():
    assert allocate(1000, [0, 1, 1]) == [0, 500, 500]


@pytest.mark.parametrize("bad_weights", [[], [1, -1], [0, 0]])
def test_bad_weights_raise(bad_weights):
    with pytest.raises(ValueError):
        allocate(1000, bad_weights)


def test_random_cases_always_tie_out():
    rng = random.Random(42)
    for _ in range(500):
        weights = [rng.randint(0, 10_000_000) for _ in range(rng.randint(1, 60))]
        if sum(weights) == 0:
            continue
        total = rng.randint(-10**10, 10**10)
        shares = allocate(total, weights)
        assert len(shares) == len(weights)
        assert sum(shares) == total
        largest = weights.index(max(weights))
        for i, (share, w) in enumerate(zip(shares, weights)):
            exact = Fraction(total * w, sum(weights))
            if i == largest:
                # the plug: off by less than one cent per LP
                assert abs(share - exact) < len(weights)
            else:
                # everyone else: within 1 cent of the exact share
                assert abs(share - exact) < 1
