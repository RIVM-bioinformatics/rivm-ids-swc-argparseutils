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


# unit tests

from unittest.mock import MagicMock
import pytest

# In case tests are moved elsewhere:
# from your_module import _is_strict_float_str
# from your_module import _is_strict_int_str
# from your_module import _check_na
# from your_module import float_or_na
# from your_module import int_or_na
# from your_module import numeric_or_na

# --- 1. TESTS FOR INTERNAL HELPERS ---

@pytest.mark.parametrize("value, expected", [
    ("1.5", True),
    ("-0.005", True),
    ("1e-5", True),
    ("1.", True),
    (".5", True),
    ("514", False),  # Treated as int, not float
    ("abc", False),
])
def test_is_strict_float_str(value, expected):
    assert _is_strict_float_str(value) == expected


@pytest.mark.parametrize("value, expected", [
    ("514", True),
    ("-42", True),
    ("+10", True),
    ("1.5", False),
    ("abc", False),
    ("True",False),
    #(True,False)
])
def test_is_strict_int_str(value, expected):
    assert _is_strict_int_str(value) == expected


@pytest.mark.parametrize("value", [
    None, "NA", "na", "  nA  ", "NAN", "nan", "<NAN>"
])
def test_check_na_positive(value):
    assert _check_na(value) is True


def test_check_na_third_party_mocks():
    # Simulate np.nan / float('nan') which evaluates true under math.isnan()
    assert _check_na(float('nan')) is True

    # Simulate pd.NA or np.nan string casting behavior
    mock_pd_na = MagicMock()
    mock_pd_na.__str__.return_value = "NA"
    assert _check_na(mock_pd_na) is True

    mock_np_nan = MagicMock()
    mock_np_nan.__str__.return_value = "NaN"
    assert _check_na(mock_np_nan) is True


# --- 2. TESTS FOR float_or_na ---

@pytest.mark.parametrize("value, expected", [
    ("1.5", 1.5),
    ("-0.05", -0.05),
    (".5", 0.5),
    ("1e-3", 0.001),
    ("NA", None),
    (None, None),
])
def test_float_or_na_success(value, expected):
    assert float_or_na(value) == expected


@pytest.mark.parametrize("value", [
    "514",  # Strict rejection of integer strings
    "0",  # Strict rejection of integer strings
    "abc",  # Garbage string
    100,  # Programmatic primitive int
])
def test_float_or_na_failure(value):
    with pytest.raises(argparse.ArgumentTypeError):
        float_or_na(value)

# --- 3. TESTS FOR int_or_na ---

@pytest.mark.parametrize("value, expected", [
    ("514", 514),
    ("-42", -42),
    ("0", 0),
    ("NA", None),
    (None, None),
])
def test_int_or_na_success(value, expected):
    assert int_or_na(value) == expected

@pytest.mark.parametrize("value", [
    "1.5",  # Strict rejection of float strings
    "1e-3",  # Rejection of scientific notation float strings
    "abc",  # Garbage string
    12.34,  # Programmatic float object
])
def test_int_or_na_failure(value):
    with pytest.raises(argparse.ArgumentTypeError):
        int_or_na(value)


# --- 4. TESTS FOR numeric_or_na ---

@pytest.mark.parametrize("value, expected_type, expected_value", [
    ("514", int, 514),
    ("-42", int, -42),
    ("1.5", float, 1.5),
    ("-0.05", float, -0.05),
    (100, int, 100),  # Programmatic int verification
    (5.5, float, 5.5),  # Programmatic float verification
])
def test_numeric_or_na_success(value, expected_type, expected_value):
    result = numeric_or_na(value)
    assert result == expected_value
    assert isinstance(result, expected_type)


@pytest.mark.parametrize("value", [
    "NA", "nan", None
])
def test_numeric_or_na_na_handling(value):
    assert numeric_or_na(value) is None


@pytest.mark.parametrize("value", [
    "abc", "1.5.5", "12a"
])
def test_numeric_or_na_failure(value):
    with pytest.raises(argparse.ArgumentTypeError):
        numeric_or_na(value)
