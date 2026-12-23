import pytest

from modules.fuzzer.wordlist import WordlistError, load_words


def test_loads_skips_blanks_comments_and_duplicates(tmp_path):
    path = tmp_path / "w.txt"
    path.write_text("# a comment\nadmin\n\n  login  \nadmin\n", encoding="utf-8")
    assert load_words(path) == ["admin", "login"]


def test_extensions_come_after_the_bare_words(tmp_path):
    path = tmp_path / "w.txt"
    path.write_text("admin\nlogin\n", encoding="utf-8")
    assert load_words(path, extensions=["php", "bak"]) == [
        "admin",
        "login",
        "admin.php",
        "login.php",
        "admin.bak",
        "login.bak",
    ]


def test_missing_file_is_an_error(tmp_path):
    with pytest.raises(WordlistError, match="cannot read"):
        load_words(tmp_path / "nope.txt")


def test_empty_file_is_an_error(tmp_path):
    path = tmp_path / "w.txt"
    path.write_text("\n# only comments\n\n", encoding="utf-8")
    with pytest.raises(WordlistError, match="no usable entries"):
        load_words(path)


def test_vendored_wordlists_are_present_and_usable():
    from modules.fuzzer.config import DEFAULT_WORDLIST

    assert len(load_words(DEFAULT_WORDLIST)) > 1000
