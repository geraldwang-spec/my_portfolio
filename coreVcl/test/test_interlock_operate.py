from email.policy import EmailPolicy
import pytest

from modules.sql_module import Base, DatabaseManager
from production.modules import Employee
from production.setting.config_process import ConfigProcess


@pytest.fixture
def db(tmp_path) -> DatabaseManager:
    print(f"tmp_path={tmp_path}")
    d = DatabaseManager(db_url=f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(d.engine)
    yield d
    d.engine.dispose()


@pytest.fixture
def repo(db) -> ConfigProcess:
    return ConfigProcess(db)


def test_add_employee(repo: ConfigProcess) -> None:
    ws = repo.add_workspace("test_workspace", "Asia/Taipei")
    em = repo.add_employee(ws.id, "EN001", "王小明", "operator")
    assert ws.id is not None
    assert ws.id == em.workspace_id
    assert em.employee_no == "EN001"
    assert em.name == "王小明"
