""" custom type functions typically (re)used in rich argparse menus """

# Imports
import argparse
import math
import re
from typing import Any, Union

def _check_na(value: Any) -> bool:
    """
    Check if a value represents a missing, disabled, or NaN value.

    Handles explicit Python None, string representations ('NA', 'NAN'),
    and programmatic float/third-party NaN objects without explicit imports.

    Parameters
    ----------
    value : Any
        The input value to analyze.

    Returns
    -------
    bool
        True if the value represents an 'NA' or NaN condition, False otherwise.
    """
    if value is None:
        return True

    # Check for CLI string inputs and string versions of external NaN objects
    val_str = str(value).strip().upper()
    if val_str in ("NA", "NAN", "<NAN>"):
        return True

    # Check for programmatic native or third-party float NaN objects
    try:
        if isinstance(value, float) and math.isnan(value):
            return True
    except TypeError:
        pass

    return False


def _is_strict_float_str(s: str) -> bool:
    """Check if a string structurally represents a float, not an integer."""
    # Matches scientific notation (1e-5) or explicit decimals (1.0, .5, 5.)
    return bool(re.match(r'^[+-]?(?:\d+\.\d*|\.\d+|\d+(?:[eE][+-]?\d+))$', s))


def _is_strict_int_str(s: str) -> bool:
    """Check if a string structurally represents an integer."""
    return bool(re.match(r'^[+-]?\d+$', s))


def float_or_na(value: Any) -> Union[float, None]:
    """
    Convert a value strictly to a float or None. Rejects integer structures.

    Parameters
    ----------
    value : Any
        The input value to be parsed.

    Returns
    -------
    float or None
        The parsed float, or None if it represents a missing/disabled value.

    Raises
    ------
    argparse.ArgumentTypeError
        If the value is an integer, an invalid string, or cannot be parsed.
    """
    if _check_na(value):
        return None

    # Reject strict Python integers passed programmatically (e.g., via defaults)
    if type(value) is int:
        raise argparse.ArgumentTypeError(f"Value '{value}' is an integer, expected a strict float.")

    # Enforce strict float structure on string inputs
    val_str = str(value).strip().upper()
    if not _is_strict_float_str(val_str):
        raise argparse.ArgumentTypeError(f"Invalid strict float value: '{value}'")

    try:
        # still required next to _is_strict_float_str: e.g. "1e10000000" --> inf
        return float(value)
    except (ValueError, TypeError):
        raise argparse.ArgumentTypeError(f"Invalid float value: '{value}'")


def int_or_na(value: Any) -> Union[int, None]:
    """
    Convert a value strictly to an integer or None. Rejects float structures.

    Parameters
    ----------
    value : Any
        The input value to be parsed.

    Returns
    -------
    int or None
        The parsed integer, or None if it represents a missing/disabled value.

    Raises
    ------
    argparse.ArgumentTypeError
        If the value contains decimals, is invalid, or cannot be parsed.
    """
    if _check_na(value):
        return None

    # Reject programmatic floats passed via defaults
    if isinstance(value, float):
        raise argparse.ArgumentTypeError(f"Value '{value}' is a float, expected a strict integer.")

    # Enforce strict integer structure on string inputs
    val_str = str(value).strip().upper()
    if not _is_strict_int_str(val_str):
        raise argparse.ArgumentTypeError(f"Invalid strict integer value: '{value}'")

    try:
        return int(value)
    except (ValueError, TypeError):
        raise argparse.ArgumentTypeError(f"Invalid integer value: '{value}'")


def numeric_or_na(value: Any) -> Union[int, float, None]:
    """
    Convert a value to a numeric type (int or float) or None, preserving specific types.

    Parameters
    ----------
    value : Any
        The input value to be parsed.

    Returns
    -------
    int, float, or None
        The parsed number (preserving its int/float nature), or None if disabled.

    Raises
    ------
    argparse.ArgumentTypeError
        If the value cannot be parsed into either a valid integer or float.
    """
    if _check_na(value):
        return None

    # If it is already a Python primitive int or float object, trust it
    if type(value) in (int, float):
        return value

    # If it's a CLI string, check layout structurally
    val_str = str(value).strip().upper()
    if _is_strict_int_str(val_str):
        return int(value)
    elif _is_strict_float_str(val_str):
        return float(value)

    # Fallback to general parsing if regex didn't catch an edge case object layout
    try:
        if val_str.isdigit():
            return int(value)
        return float(value)
    except (ValueError, TypeError):
        raise argparse.ArgumentTypeError(f"Invalid numeric value: '{value}'")
