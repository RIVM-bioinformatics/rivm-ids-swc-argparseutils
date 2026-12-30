"""Unit tests for dynamic argparse help actions."""

import argparse

import pytest

from rivm_ids_swc_argparseutils.actions import (
    DynamicHelpTopicAction,
    DynamicHelpTopicShowMarkDownAction,
)


@pytest.mark.parametrize(
    "content, expected_output",
    [
        pytest.param("Additional help", "Additional help\n", id="content"),
        pytest.param("", "", id="empty-content"),
    ],
)
def test_dynamic_help_action_prints_content_and_exits(
    content, expected_output, capsys
):
    class FixedContentAction(DynamicHelpTopicAction):
        def generate_content(self) -> str:
            return content

    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", action=FixedContentAction)

    with pytest.raises(SystemExit) as exc_info:
        parser.parse_args(["--topic"])

    assert exc_info.value.code == 0
    assert capsys.readouterr().out == expected_output


def test_dynamic_help_action_allows_generate_content_to_print(capsys):
    class PrintingAction(DynamicHelpTopicAction):
        def generate_content(self) -> str:
            print("Generated directly")
            return ""

    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", action=PrintingAction)

    with pytest.raises(SystemExit) as exc_info:
        parser.parse_args(["--topic"])

    assert exc_info.value.code == 0
    assert capsys.readouterr().out == "Generated directly\n"


def test_base_action_requires_generate_content_implementation():
    action = DynamicHelpTopicAction(["--topic"], "topic")

    with pytest.raises(NotImplementedError):
        action.generate_content()


def test_markdown_action_reads_and_renders_configured_file(tmp_path, capsys):
    markdown_file = tmp_path / "help.md"
    markdown_file.write_text("# Topic\n\nMarkdown details.\n", encoding="utf-8")

    class MarkdownAction(DynamicHelpTopicShowMarkDownAction):
        MARKDOWN_FILE = markdown_file

    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", action=MarkdownAction)

    with pytest.raises(SystemExit) as exc_info:
        parser.parse_args(["--topic"])

    assert exc_info.value.code == 0
    output = capsys.readouterr().out
    assert "Topic" in output
    assert "Markdown details." in output


def test_markdown_action_propagates_missing_file_error(tmp_path):
    class MissingMarkdownAction(DynamicHelpTopicShowMarkDownAction):
        MARKDOWN_FILE = tmp_path / "missing.md"

    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", action=MissingMarkdownAction)

    with pytest.raises(FileNotFoundError):
        parser.parse_args(["--topic"])
