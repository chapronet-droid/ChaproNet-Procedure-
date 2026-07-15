"""
Input validation helpers shared across the app.

The most important rule enforced here: gross margin must be a valid
percentage strictly less than 100%, otherwise the
"Selling Price = Cost / (1 - Margin)" formula divides by zero or goes
negative. We also cap margin at a sane configurable ceiling so a typo
(e.g. 95%) doesn't produce an absurd price.
"""


class ValidationError(Exception):
    pass


def validate_margin_pct(margin_pct: float, max_allowed_pct: float = 0.60, label: str = "Gross margin") -> None:
    if margin_pct is None:
        raise ValidationError(f"{label} is required.")
    if margin_pct < 0:
        raise ValidationError(f"{label} cannot be negative.")
    if margin_pct >= 1:
        raise ValidationError(f"{label} must be less than 100% (division by zero in pricing formula).")
    if margin_pct > max_allowed_pct:
        raise ValidationError(
            f"{label} of {margin_pct:.0%} exceeds the configured maximum of {max_allowed_pct:.0%}."
        )


def validate_margin_ordering(minimum_margin_pct: float, target_margin_pct: float) -> list:
    """Returns a list of warning strings (does not raise) if ordering looks off."""
    warnings = []
    if minimum_margin_pct > target_margin_pct:
        warnings.append(
            "Minimum acceptable gross margin is set higher than the target gross margin. "
            "Check pricing configuration."
        )
    return warnings


def validate_positive_number(value, label: str) -> None:
    if value is None or value < 0:
        raise ValidationError(f"{label} must be zero or a positive number.")
