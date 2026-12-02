"""Shipping fee calculation."""


def shipping_fee(weight_kg: float) -> float:
    # Base fee covers the first 2 kg; each extra kg costs 3.
    if weight_kg <= 2:
        return 5.0
    return 5.0 + 3.0 * (weight_kg - 2)
