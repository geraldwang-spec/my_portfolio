import logging
import re
from collections.abc import Iterator

import pytest

from modules.logging_config import setup_logging


@pytest.fixture(autouse=True)
def restore_logging() -> Iterator[None]:
    root = logging.getLogger()
    saved_handlers, saved_level = root.handlers[:], root.level
    yield
    for h in root.handlers:
        if h not in saved_handlers:
            h.close()
    root.handlers[:] = saved_handlers
    root.setLevel(saved_level)


def test_root_level_is_applied() -> None:
    setup_logging("ERROR")
    assert logging.getLogger().level == logging.ERROR


def test_format_goes_to_stderr(capsys: pytest.CaptureFixture[str]) -> None:
    name, msg = "production", "customer create: ACME"
    pattern = rf"^\d{{4}}-\d{{2}}-\d{{2}} [\d:,]+ INFO \[{re.escape(name)}\] {re.escape(msg)}$"
    setup_logging("INFO")
    logging.getLogger(name).info(msg)
    err = capsys.readouterr().err
    assert re.search(
        pattern,
        err,
        re.MULTILINE,
    )


def test_below_level_is_dropped(capsys: pytest.CaptureFixture[str]) -> None:
    setup_logging("WARNING")
    logging.getLogger("x").info("hidden")
    assert "hidden" not in capsys.readouterr().err


def test_default_level_is_info(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("LOG_LEVEL", raising=False)
    setup_logging()
    logging.getLogger("x").info("QOO")
    logging.getLogger("cc").debug("QCC")
    err = capsys.readouterr().err
    assert "QOO" in err
    assert "QCC" not in err


def test_existing_loggers_still_work(capsys: pytest.CaptureFixture[str]) -> None:
    early = logging.getLogger("auto.demo")
    setup_logging("INFO")
    early.info("still alive")
    assert "still alive" in capsys.readouterr().err


def test_level_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "INFO")
    setup_logging()
    assert logging.getLogger().level == logging.INFO

def test_invalid_level_raises()->None:
    with pytest.raises(ValueError):
        setup_logging("VERBOSE")

def test_calling_twice_does_not_duplicate(capsys:pytest.CaptureFixture[str])->None:
    setup_logging("INFO")
    setup_logging("INFO")
    logging.getLogger("CC").info("ONE")
    lll = capsys.readouterr()
    print(f"{lll.err}")
    assert capsys.readouterr().err.count("ONE") == 1
