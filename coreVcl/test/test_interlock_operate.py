import pytest

from modules.sql_module import Base, DatabaseManager


@pytest.fixture
def db(tmp_path) -> DatabaseManager:
    print(f"tmp_path={tmp_path}")
    d = DatabaseManager(db_url=f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(d.engine)
    return d
