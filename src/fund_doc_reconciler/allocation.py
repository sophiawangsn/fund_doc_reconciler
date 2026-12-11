"""Pro-rata allocation with exact cents.

Problem: split $1,000,000.00 across 3 LPs with equal commitments.
Each exact share is $333,333.333..., which can't be paid in cents.
Rounding each share separately gives totals that are off by a cent or two.

Rounding rule (fund-admin convention):
1. Compute each LP's share and round it DOWN to the cent
2. Leftover cents = total - sum(rounded-down shares)
3. Give the whole leftover (the rounding plug) to the LP with the
   largest commitment; on a tie, the first one in the list

Negative totals (e.g. a loss to allocate): allocate abs(total), then flip
the sign of every share, because Python's // rounds negative numbers
toward -infinity (-10 // 3 == -4).

Run the tests with:  pytest tests/test_allocation.py -v
"""

from fund_doc_reconciler.models import Cents


def allocate(total: Cents, weights: list[int]) -> list[Cents]:
    """Split `total` cents across LPs in proportion to `weights` (e.g. commitments).

    Returns a list the same length as `weights`, where:
    - the shares add up to exactly `total`
    - every share except the largest LP's is within 1 cent of its exact amount;
      the largest LP absorbs the rounding plug

    Raises ValueError if `weights` is empty, has a negative value,
    or adds up to 0.
    """
    if not weights:
        raise ValueError("weights must not be empty")
    
    if any(w < 0 for w in weights):
        raise ValueError("weights must not be negative")

    result = []
    total_commitments = sum(weights)

    if total_commitments == 0:
        raise ValueError("weights must not add up to 0")

    for weight in weights:
        result.append(abs(total) * weight // total_commitments)

    leftover = abs(total) - sum(result)
    i = weights.index(max(weights))
    result[i] += leftover

    if total < 0:
        result = [-item for item in result]

    return result

