"""Progress lines are emitted on the cadence, with numbers in them."""

from modules.fuzzer import fuzzer as fuzzer_module
from modules.fuzzer.fuzzer import fuzz
from tests.fuzzer.test_fuzz import make_config, transport


async def test_progress_lines_carry_counts(tmp_path, monkeypatch):
    monkeypatch.setattr(fuzzer_module, "PROGRESS_EVERY_S", 0.0)
    lines: list[str] = []

    await fuzz(make_config(tmp_path), transport=transport(), progress=lines.append)

    assert lines
    assert "words" in lines[-1]
    assert "req/s" in lines[-1]
    assert lines[-1].split("/")[0].strip().isdigit()
