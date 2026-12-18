import math

import voluptuous as vol

from .const import VALUES_MAPPING


def get_value_key(input_value: str) -> str | None:
    """
    Returns the key corresponding to the given input_value
    in the VALUES_MAPPING dictionary by directly comparing
    the value without normalization.
    """
    for key, alternatives in VALUES_MAPPING.items():
        if input_value in alternatives:
            return key
    return None


def finite_float(value: object) -> float:
    """Accept finite numbers and numeric YAML strings, excluding booleans."""
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise vol.Invalid("Expected a number")
    try:
        number = float(value)
    except (ValueError, OverflowError) as err:
        raise vol.Invalid("Expected a number") from err
    if not math.isfinite(number):
        raise vol.Invalid("Expected a finite number")
    return number
