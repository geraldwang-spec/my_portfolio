from collections.abc import Iterator
import logging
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
    
def test_root_level_is_applied()->None:
    setup_logging("ERROR")
    assert logging.getLogger().level == logging.ERROR
