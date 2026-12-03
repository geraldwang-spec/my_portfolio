from production.db_errors import is_unique_violation
from production.errors import DuplicateError
from production.modules import Unit, UnitStatus
from sqlalchemy.exc import IntegrityError

from modules.sql_module import DatabaseManager


class InterlockDBProcess:
    def __init__(self, db_m: DatabaseManager) -> None:
        self._db_m = db_m

    def add_sn_to_units(self, workspace_id: int, sn: str, part_id: int) -> Unit:
        with self._db_m.get_session() as session:
            unit = Unit(
                workspace_id=workspace_id,
                part_id=part_id,
                sn=sn.strip(),
                status=UnitStatus.WIP,
            )
            session.add(unit)
            try:
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_unique_violation(e):
                    raise DuplicateError("Units", unit.sn) from e
                raise
            session.expunge(unit)
            return unit
