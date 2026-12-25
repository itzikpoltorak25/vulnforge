"""Reading a scope file off disk."""

import tomllib
from pathlib import Path

from modules.scope.models import Scope


class ScopeError(Exception):
    """The scope file is missing, unreadable or not a valid scope."""


def load_scope(path: str | Path) -> Scope:
    source = Path(path)
    try:
        raw = source.read_bytes()
    except OSError as exc:
        raise ScopeError(f"cannot read scope file {source}: {exc}") from exc

    try:
        data = tomllib.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ScopeError(f"{source} is not valid TOML: {exc}") from exc

    try:
        return Scope(**data)
    except ValueError as exc:
        raise ScopeError(f"{source} is not a valid scope: {exc}") from exc
