"""Unit tests for FASTA validation and accession matching."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from rivm_ids_swc_argparseutils.formats import fasta as fasta_module


def _records(*descriptions):
    return [SimpleNamespace(description=description) for description in descriptions]


@pytest.fixture
def parsed_fasta_files(monkeypatch):
    files = {}

    def parse_fasta(path):
        return files[str(path)]

    monkeypatch.setattr(fasta_module.tinyfasta, "FastaParser", parse_fasta)
    return files


@pytest.mark.parametrize("return_code", [0, 2, 4], ids=["valid", "warning-a", "warning-b"])
def test_validate_fasta_file_returns_path_for_accepted_codes(
    tmp_path, monkeypatch, return_code
):
    fasta_path = tmp_path / "input.fa"
    fasta_path.touch()
    validator_calls = []

    def validate(path):
        validator_calls.append(path)
        return return_code

    monkeypatch.setattr(fasta_module.FastaValidator, "fasta_validator", validate)

    assert fasta_module.validate_fasta_file(fasta_path) is fasta_path
    assert validator_calls == [fasta_path]


def test_validate_fasta_file_rejects_missing_path(tmp_path, monkeypatch):
    fasta_path = tmp_path / "missing.fa"

    def validate(_path):
        pytest.fail("The validator must not run for a missing file")

    monkeypatch.setattr(fasta_module.FastaValidator, "fasta_validator", validate)

    with pytest.raises(IOError, match="not an existing"):
        fasta_module.validate_fasta_file(fasta_path)


def test_validate_fasta_file_rejects_unaccepted_validator_code(
    tmp_path, monkeypatch
):
    fasta_path = tmp_path / "invalid.fa"
    fasta_path.touch()
    monkeypatch.setattr(
        fasta_module.FastaValidator,
        "fasta_validator",
        lambda _path: 7,
    )

    with pytest.raises(ValueError, match="code=7"):
        fasta_module.validate_fasta_file(fasta_path)


@pytest.mark.parametrize(
    "descriptions, accessions, expected",
    [
        pytest.param((), ("alpha",), False, id="empty-fasta"),
        pytest.param((">alpha description",), (), False, id="empty-request"),
        pytest.param(
            (">alpha description", ">beta second record"),
            ("alpha", "beta", "alpha"),
            True,
            id="all-first-tokens-present-with-duplicate",
        ),
        pytest.param(
            (">alpha description",),
            ("alpha description",),
            True,
            id="complete-description-present",
        ),
        pytest.param(
            (">alpha description",),
            ("alpha other-description",),
            True,
            id="matching-first-token",
        ),
        pytest.param(
            (">alpha description",),
            ("missing",),
            False,
            id="missing-accession",
        ),
        pytest.param(
            (">alpha description", ">beta second record"),
            ("alpha", "missing"),
            False,
            id="partially-missing",
        ),
    ],
)
def test_are_accessions_present_in_fasta(
    parsed_fasta_files, descriptions, accessions, expected
):
    fasta_path = Path("reference.fa")
    parsed_fasta_files[str(fasta_path)] = _records(*descriptions)
    requested_accessions = list(accessions)

    result = fasta_module.are_accessions_present_in_fasta(
        fasta_path, requested_accessions
    )

    assert result is expected
    assert requested_accessions == list(accessions)


def test_are_accessions_present_warns_for_missing_accession(parsed_fasta_files):
    fasta_path = Path("reference.fa")
    parsed_fasta_files[str(fasta_path)] = _records(">alpha description")

    with pytest.warns(UserWarning, match="accession not in"):
        result = fasta_module.are_accessions_present_in_fasta(
            fasta_path, ["missing"], warn=True
        )

    assert result is False


@pytest.mark.parametrize(
    "descriptions, accessions, expected",
    [
        pytest.param((), ("alpha",), False, id="empty-fasta"),
        pytest.param((">alpha description",), (), False, id="empty-request"),
        pytest.param(
            (">alpha description",),
            ("missing",),
            True,
            id="no-overlap",
        ),
        pytest.param(
            (">alpha description",),
            ("alpha description",),
            False,
            id="complete-description-overlap",
        ),
        pytest.param(
            (">alpha description",),
            ("alpha",),
            False,
            id="first-token-overlap",
        ),
        pytest.param(
            (">alpha description",),
            ("alpha other-description",),
            False,
            id="overlap-by-first-token",
        ),
    ],
)
def test_are_accessions_absent_in_fasta(
    parsed_fasta_files, descriptions, accessions, expected
):
    fasta_path = Path("reference.fa")
    parsed_fasta_files[str(fasta_path)] = _records(*descriptions)

    result = fasta_module.are_accessions_absent_in_fasta(
        fasta_path, list(accessions)
    )

    assert result is expected


def test_are_accessions_absent_warns_for_overlapping_accession(parsed_fasta_files):
    fasta_path = Path("reference.fa")
    parsed_fasta_files[str(fasta_path)] = _records(">alpha description")

    with pytest.warns(UserWarning, match="accession in"):
        result = fasta_module.are_accessions_absent_in_fasta(
            fasta_path, ["alpha"], warn=True
        )

    assert result is False


def test_are_no_accession_overlap_in_fasta(parsed_fasta_files):
    reference = Path("reference.fa")
    other = Path("other.fa")
    parsed_fasta_files[str(reference)] = _records(">alpha description")
    parsed_fasta_files[str(other)] = _records(">beta description")

    assert (
        fasta_module.are_no_accession_overlap_in_fasta(reference, other) is True
    )


def test_are_no_accession_overlap_warns_for_shared_accession(parsed_fasta_files):
    reference = Path("reference.fa")
    other = Path("other.fa")
    parsed_fasta_files[str(reference)] = _records(">alpha description")
    parsed_fasta_files[str(other)] = _records(">alpha other-description")

    with pytest.warns(UserWarning, match="accession in"):
        result = fasta_module.are_no_accession_overlap_in_fasta(
            reference, other, warn=True
        )

    assert result is False
