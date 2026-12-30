"""Unit tests for argparse numeric range validation."""

import argparse

import pytest

from rivm_ids_swc_argparseutils.numeric import check_number_within_range


@pytest.mark.parametrize(
    "minimum, maximum, value",
    [
        pytest.param(0, 1, "0", id="default-minimum"),
        pytest.param(0, 1, "1", id="default-maximum"),
        pytest.param(-2.5, 3.5, "-2.5", id="custom-minimum"),
        pytest.param(-2.5, 3.5, "3.5", id="custom-maximum"),
        pytest.param(-2.5, 3.5, "0", id="inside-custom-range"),
    ],
)
def test_range_checker_accepts_inclusive_bounds(minimum, maximum, value):
    checker = check_number_within_range(minimum, maximum)

    assert checker(value) == value


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("-0.01", id="below-minimum"),
        pytest.param("1.01", id="above-maximum"),
        pytest.param("nan", id="nan"),
        pytest.param("inf", id="positive-infinity"),
        pytest.param("-inf", id="negative-infinity"),
    ],
)
def test_range_checker_rejects_out_of_range_and_nonfinite_values(value):
    checker = check_number_within_range()

    with pytest.raises(argparse.ArgumentTypeError):
        checker(value)


def test_range_checker_rejects_non_numeric_value():
    checker = check_number_within_range()

    with pytest.raises(ValueError):
        checker("not-a-number")
