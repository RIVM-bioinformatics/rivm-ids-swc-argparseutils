"""Unit tests for argparse help-label wrappers."""

import pytest

from rivm_ids_swc_argparseutils.argumentlabels import (
    label_deprecated_arg,
    label_expert_arg,
    label_notimplemented_arg,
)


EXPERT_NOTE = "EXPERT FLAG: use(full) only for pipeline developers"
NOT_IMPLEMENTED_NOTE = (
    "NotYetImplemented FLAG: program either ignores or will even fail "
    "when using this flag"
)
DEPRECATED_NOTE = "DEPRECATED FLAG: program no longer supports it"
MISSING = object()


@pytest.mark.parametrize(
    "decorator, help_text, expected_help",
    [
        pytest.param(label_expert_arg, None, f"[{EXPERT_NOTE}]", id="expert-none"),
        pytest.param(label_expert_arg, MISSING, f"[{EXPERT_NOTE}]", id="expert-omitted"),
        pytest.param(label_expert_arg, "", f"[{EXPERT_NOTE}]", id="expert-empty"),
        pytest.param(
            label_expert_arg,
            "Existing help",
            f"Existing help [{EXPERT_NOTE}]",
            id="expert-existing",
        ),
        pytest.param(
            label_notimplemented_arg,
            None,
            f"[{NOT_IMPLEMENTED_NOTE}]",
            id="notimplemented-none",
        ),
        pytest.param(
            label_notimplemented_arg,
            MISSING,
            f"[{NOT_IMPLEMENTED_NOTE}]",
            id="notimplemented-omitted",
        ),
        pytest.param(
            label_notimplemented_arg,
            "",
            f"[{NOT_IMPLEMENTED_NOTE}]",
            id="notimplemented-empty",
        ),
        pytest.param(
            label_notimplemented_arg,
            "Existing help",
            f"Existing help [{NOT_IMPLEMENTED_NOTE}]",
            id="notimplemented-existing",
        ),
        pytest.param(
            label_deprecated_arg,
            None,
            f"[{DEPRECATED_NOTE}]",
            id="deprecated-none",
        ),
        pytest.param(
            label_deprecated_arg,
            MISSING,
            f"[{DEPRECATED_NOTE}]",
            id="deprecated-omitted",
        ),
        pytest.param(
            label_deprecated_arg,
            "",
            f"[{DEPRECATED_NOTE}]",
            id="deprecated-empty",
        ),
        pytest.param(
            label_deprecated_arg,
            "Existing help",
            f"[{DEPRECATED_NOTE}] Existing help",
            id="deprecated-existing",
        ),
    ],
)
def test_label_wrappers_transform_help_and_forward_arguments(
    decorator, help_text, expected_help
):
    calls = []
    action_result = object()

    def add_argument(*args, **kwargs):
        calls.append((args, kwargs.copy()))
        return action_result

    wrapped_add_argument = decorator(add_argument)
    forwarded_kwargs = {"dest": "value"}
    if help_text is not MISSING:
        forwarded_kwargs["help"] = help_text

    result = wrapped_add_argument("--value", **forwarded_kwargs)

    assert result is action_result
    assert calls == [
        (
            ("--value",),
            {"dest": "value", "help": expected_help},
        )
    ]
