"""Unit tests for custom argparse types."""

import argparse
from unittest.mock import MagicMock

import pytest

from rivm_ids_swc_argparseutils.custom_types import (
    _check_na,
    _is_strict_float_str,
    _is_strict_int_str,
    float_or_na,
    int_or_na,
    numeric_or_na,
)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("1.5", True),
        ("-0.005", True),
        ("1e-5", True),
        ("1.", True),
        (".5", True),
        ("514", False),
        ("abc", False),
    ],
)
def test_is_strict_float_str(value, expected):
    assert _is_strict_float_str(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        ("514", True),
        ("-42", True),
        ("+10", True),
        ("1.5", False),
        ("abc", False),
        ("True", False),
    ],
)
def test_is_strict_int_str(value, expected):
    assert _is_strict_int_str(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        None,
        "NA",
        "na",
        "  nA  ",
        "NAN",
        "nan",
        "<NAN>",
    ],
)
def test_check_na_positive(value):
    assert _check_na(value) is True


def test_check_na_third_party_mocks():
    # Simulate np.nan / float('nan') which evaluates true under math.isnan()
    assert _check_na(float("nan")) is True

    # Simulate pd.NA or np.nan string casting behavior
    mock_pd_na = MagicMock()
    mock_pd_na.__str__.return_value = "NA"
    assert _check_na(mock_pd_na) is True

    mock_np_nan = MagicMock()
    mock_np_nan.__str__.return_value = "NaN"
    assert _check_na(mock_np_nan) is True


@pytest.mark.parametrize(
    "value, expected",
    [
        ("1.5", 1.5),
        ("-0.05", -0.05),
        (".5", 0.5),
        ("1e-3", 0.001),
        ("NA", None),
        (None, None),
    ],
)
def test_float_or_na_success(value, expected):
    assert float_or_na(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "514",
        "0",
        "abc",
        100,
    ],
)
def test_float_or_na_failure(value):
    with pytest.raises(argparse.ArgumentTypeError):
        float_or_na(value)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("514", 514),
        ("-42", -42),
        ("0", 0),
        ("NA", None),
        (None, None),
    ],
)
def test_int_or_na_success(value, expected):
    assert int_or_na(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "1.5",
        "1e-3",
        "abc",
        12.34,
    ],
)
def test_int_or_na_failure(value):
    with pytest.raises(argparse.ArgumentTypeError):
        int_or_na(value)


@pytest.mark.parametrize(
    "value, expected_type, expected_value",
    [
        ("514", int, 514),
        ("-42", int, -42),
        ("1.5", float, 1.5),
        ("-0.05", float, -0.05),
        (100, int, 100),
        (5.5, float, 5.5),
    ],
)
def test_numeric_or_na_success(value, expected_type, expected_value):
    result = numeric_or_na(value)
    assert result == expected_value
    assert isinstance(result, expected_type)


@pytest.mark.parametrize(
    "value",
    [
        "NA",
        "nan",
        None,
    ],
)
def test_numeric_or_na_na_handling(value):
    assert numeric_or_na(value) is None


@pytest.mark.parametrize(
    "value",
    [
        "abc",
        "1.5.5",
        "12a",
    ],
)
def test_numeric_or_na_failure(value):
    with pytest.raises(argparse.ArgumentTypeError):
        numeric_or_na(value)
