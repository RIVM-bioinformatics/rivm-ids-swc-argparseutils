"""Unit tests for argparse helper functions."""

import argparse

import pytest

from rivm_ids_swc_argparseutils.shortcuts import (
    as_argparse_type,
    get_flags_from_dest,
)


def test_get_flags_from_dest_returns_all_option_aliases():
    parser = argparse.ArgumentParser()
    parser.add_argument("-v", "--verbose", dest="verbosity")

    assert get_flags_from_dest(parser, "verbosity") == ["-v", "--verbose"]


def test_get_flags_from_dest_returns_empty_list_for_unknown_destination():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verbose", action="store_true")

    assert get_flags_from_dest(parser, "missing") == []


def test_get_flags_from_dest_returns_empty_list_for_positional_argument():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file")

    assert get_flags_from_dest(parser, "input_file") == []


def test_as_argparse_type_returns_validator_result():
    def validator(value):
        return value.upper()

    wrapped_validator = as_argparse_type(validator)

    assert wrapped_validator("sample") == "SAMPLE"


@pytest.mark.parametrize(
    "exception_type",
    [
        pytest.param(ValueError, id="value-error"),
        pytest.param(RuntimeError, id="runtime-error"),
    ],
)
def test_as_argparse_type_converts_validator_errors(exception_type):
    def validator(_value):
        raise exception_type("invalid value")

    wrapped_validator = as_argparse_type(validator)

    with pytest.raises(argparse.ArgumentTypeError, match="invalid value"):
        wrapped_validator("sample")
