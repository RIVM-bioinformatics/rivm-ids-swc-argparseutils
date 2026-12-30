"""Docstring assigned programmatically."""

import argparse
from typing import Any, Callable

__doc__ = """ Functions that (temporarily) label the help_text of an argparse --flag with a special note to the user """

def label_expert_arg(
    add_arg_func: Callable[..., argparse.Action],
) -> Callable[..., argparse.Action]:
    """Append the expert note; missing or None help text is treated as empty."""
    def wrapper(*args: Any, **kwargs: Any) -> argparse.Action:
        note = "EXPERT FLAG: use(full) only for pipeline developers"
        help_text = kwargs.get('help')
        if help_text is None:
            help_text = ""
        kwargs['help'] = f"{help_text}\n[{note}]" if help_text else f"[{note}]"
        return add_arg_func(*args, **kwargs)
    return wrapper

def label_notimplemented_arg(
    add_arg_func: Callable[..., argparse.Action],
) -> Callable[..., argparse.Action]:
    """Append the not-implemented note; missing or None help text is treated as empty."""
    def wrapper(*args: Any, **kwargs: Any) -> argparse.Action:
        note = "NotYetImplemented FLAG: program either ignores or will even fail when using this flag"
        help_text = kwargs.get('help')
        if help_text is None:
            help_text = ""
        kwargs['help'] = f"{help_text}\n[{note}]" if help_text else f"[{note}]"
        return add_arg_func(*args, **kwargs)
    return wrapper

def label_deprecated_arg(
    add_arg_func: Callable[..., argparse.Action],
) -> Callable[..., argparse.Action]:
    """Prefix the deprecated note; missing or None help text is treated as empty."""
    def wrapper(*args: Any, **kwargs: Any) -> argparse.Action:
        note = "DEPRECATED FLAG: program no longer supports it"
        help_text = kwargs.get('help')
        if help_text is None:
            help_text = ""
        kwargs['help'] = f"[{note}]\n{help_text}" if help_text else f"[{note}]"
        return add_arg_func(*args, **kwargs)
    return wrapper