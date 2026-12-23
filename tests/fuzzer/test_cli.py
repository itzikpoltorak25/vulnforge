import pytest

from modules.fuzzer.__main__ import main


def test_show_wordlists_lists_the_bundled_lists(capsys):
    assert main(["--show-wordlists"]) == 0
    out = capsys.readouterr().out

    for name in (
        "common.txt",
        "quickhits.txt",
        "raft-small-files.txt",
        "raft-small-directories.txt",
        "raft-medium-directories.txt",
    ):
        assert name in out
    assert "(CLI default)" in out


def test_missing_target_and_rate_is_an_error():
    with pytest.raises(SystemExit):
        main([])
