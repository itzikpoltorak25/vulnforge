"""Wordlist loading and extension expansion."""

from pathlib import Path


class WordlistError(ValueError):
    pass


def load_words(path: Path, *, extensions: list[str] | None = None) -> list[str]:
    """Read a wordlist, dropping blanks and comments, then expand extensions.

    Bare words come first, then one block per extension, so a run that hits
    its request budget spends it on the plain names before the permutations.
    """
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise WordlistError(f"cannot read wordlist {path}: {exc}") from exc

    words: dict[str, None] = {}
    for line in text.splitlines():
        word = line.strip()
        if word and not word.startswith("#"):
            words[word] = None

    if not words:
        raise WordlistError(f"wordlist {path} contains no usable entries")

    ordered = list(words)
    for ext in extensions or []:
        ordered.extend(f"{word}.{ext}" for word in words)

    return ordered
