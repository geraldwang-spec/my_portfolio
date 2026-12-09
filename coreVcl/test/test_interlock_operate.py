import pytest
from production.errors import NotFoundError
from production.modules import Workspace
from production.setting.basic_db_process import ConfigProcess

from modules.sql_module import Base, DatabaseManager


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

@pytest.fixture
def ws_id(db:DatabaseManager)->int:
    with db.get_session() as s:
        ws = Workspace(
            name="test_ws",
            timezone = "ASIA/TAIPEI",
        )
        s.add(ws)
        s.commit()
        return ws.id

def test_add_employee(repo: ConfigProcess) -> None:
    ws = repo.add_workspace("test_workspace", "Asia/Taipei")
    em = repo.add_employee(ws.id, "EN001", "王小明", "operator")
    assert ws.id is not None
    assert ws.id == em.workspace_id
    assert em.employee_no == "EN001"
    assert em.name == "王小明"

def test_update_employee_status(repo:ConfigProcess)->None:
    ws = repo.add_workspace("test_workspace", "Asia/Taipei")
    em = repo.add_employee(ws.id, "EN001", "王小明", "operator")
    assert ws.id is not None
    assert ws.id == em.workspace_id
    assert em.employee_no == "EN001"
    assert em.name == "王小明"
    repo.deactivate_employee(ws.id, em.employee_no)
    em2 = repo.get_employee(ws.id, em.employee_no)
    assert em2 is not None
    assert not em2.is_active

def test_detete_employee(ws_id: int, repo: ConfigProcess) -> None:
    em = repo.add_employee(ws_id, "EN001", "王小明", "operator")
    repo.delete_employee(ws_id, em.employee_no)
    assert repo.get_employee(ws_id, em.employee_no) is None

def test_delete_employee_not_found(ws_id: int, repo: ConfigProcess) -> None:
    with pytest.raises(NotFoundError, match="AAA"):
        repo.delete_employee(ws_id, "AAA")


def test_detete_employee_of_other_workspace(repo: ConfigProcess) -> None:
    ws1 = repo.add_workspace("test_workspace", "Asia/Taipei")
    em1 = repo.add_employee(ws1.id, "EN001", "王小明", "operator")
    ws2 = repo.add_workspace("test_workspace1", "Asia/Taipei")
    em2 = repo.add_employee(ws2.id, "EN002", "Amy", "operator")

    with pytest.raises(NotFoundError):
        repo.delete_employee(ws1.id, em2.employee_no)
    assert repo.get_employee(ws1.id, em1.employee_no) is not None





