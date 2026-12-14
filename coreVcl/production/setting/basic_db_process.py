from datetime import time
from typing import Any

from production import modules
from production.db_errors import is_fk_violation, is_unique_violation
from production.errors import (
    BomLockError,
    DuplicateError,
    InUseError,
    InvalidBomError,
    NotFoundError,
)
from production.modules import (
    Customer,
    Employee,
    Part,
    PartBom,
    PartStatus,
    PartType,
    Project,
    Site,
    Station,
    Workspace,
    WorkspaceMember,
)
from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.session import Session

from modules.sql_module import DatabaseManager


class ConfigProcess:
    def __init__(self, db_m: DatabaseManager) -> None:
        self._db_m = db_m

    # workspace
    def add_workspace(self, name: str, zone: str) -> Workspace:
        with self._db_m.get_session() as session:
            ws = Workspace(name=name, timezone=zone)
            session.add(ws)
            try:
                session.commit()
            except IntegrityError as e:
                if is_unique_violation(e):
                    raise DuplicateError("workspace", name) from e
                raise
            session.expunge(ws)
            return ws

    def get_workspace(self, workspace_id: int, name: str) -> Workspace | None:
        with self._db_m.get_session() as session:
            return session.scalar(
                select(Workspace).where(
                    Workspace.id == workspace_id, Workspace.name == name.strip()
                )
            )

    def delete_workspace(self, workspace_id: int, name: str) -> None:
        with self._db_m.get_session() as session:
            try:
                result = session.execute(
                    delete(Workspace).where(
                        Workspace.id == workspace_id, Workspace.name == name
                    )
                )
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_fk_violation(e):
                    raise InUseError("workspace", name) from e
                raise
            if result.rowcount == 0:
                raise NotFoundError("workspace", name)

    # site
    def add_sites(
        self, workspace_id: int, name: str, timezone: str, day_start: time
    ) -> Site:
        with self._db_m.get_session() as session:
            site = Site(
                workspace_id=workspace_id,
                name=name,
                timezone=timezone,
                day_start=day_start,
            )
            session.add(site)
            try:
                session.commit()
            except IntegrityError as e:
                if is_unique_violation(e):
                    raise DuplicateError("site", name) from e
                raise
            session.expunge(site)
            return site

    # workspace members
    def add_workspace_member(
        self, workspace_id: int, user_id: int, role: modules.Role
    ) -> WorkspaceMember:
        with self._db_m.get_session() as session:
            ws_mb = WorkspaceMember(
                workspace_id=workspace_id, user_id=user_id, role=role
            )
            try:
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_unique_violation(e):
                    raise DuplicateError("worksmember", str(role))
                raise
            session.expunge(ws_mb)
            return ws_mb

    def get_workspace_member(
        self, workspace_id: int, user_id: int
    ) -> WorkspaceMember | None:
        with self._db_m.get_session() as session:
            return session.scalar(
                select(WorkspaceMember).where(
                    WorkspaceMember.workspace_id == workspace_id,
                    WorkspaceMember.user_id == user_id,
                )
            )

    def get_workspace_members(self, user_id: int) -> list[WorkspaceMember]:
        with self._db_m.get_session() as session:
            return list(
                session.scalars(
                    select(WorkspaceMember).where(WorkspaceMember.user_id == user_id)
                )
            )

    # customer
    def add_customer(self, workspace_id: int, name: str) -> Customer:
        with self._db_m.get_session() as session:
            cus = Customer(workspace_id=workspace_id, name=name.strip())
            session.add(cus)
            try:
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_unique_violation(e):
                    raise DuplicateError("customer", cus.name) from e
                raise
            session.expunge(cus)
            return cus

    def get_customer(self, workspace_id: int, name: str) -> Customer | None:
        with self._db_m.get_session() as session:
            return session.scalar(
                select(Customer).where(
                    Customer.workspace_id == workspace_id, Customer.name == name.strip()
                )
            )

    def delete_customer(self, workspace_id: int, customer_id: int) -> None:
        with self._db_m.get_session() as session:
            try:
                result = session.execute(
                    delete(Customer).where(
                        Customer.workspace_id == workspace_id,
                        Customer.id == customer_id,
                    )
                )
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_fk_violation(e):
                    raise InUseError("customer", str(customer_id)) from e
                raise
            if result.rowcount == 0:
                raise NotFoundError("customer", str(customer_id))

    # employee
    def add_employee(
        self, workspace_id: int, employee_no: str, name: str, title: str
    ) -> Employee:
        with self._db_m.get_session() as session:
            employee = Employee(
                workspace_id=workspace_id,
                employee_no=employee_no,
                name=name,
                title=title,
            )
            session.add(employee)
            try:
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_unique_violation(e):
                    raise DuplicateError("employee", name) from e
                raise
            session.expunge(employee)
            return employee

    def get_employee(self, workspace_id: int, employee_no: str) -> Employee | None:
        with self._db_m.get_session() as session:
            return session.scalar(
                select(Employee).where(
                    Employee.workspace_id == workspace_id,
                    Employee.employee_no == employee_no,
                )
            )

    def delete_employee(self, workspace_id, employee_no: str) -> None:
        with self._db_m.get_session() as session:
            try:
                result = session.execute(
                    delete(Employee).where(
                        Employee.workspace_id == workspace_id,
                        Employee.employee_no == employee_no,
                    )
                )
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_fk_violation(e):
                    raise InUseError("employee", employee_no) from e
                raise
            if result.rowcount == 0:
                raise NotFoundError("employee", employee_no)

    def deactivate_employee(self, workspace_id: int, employee_no: str) -> None:
        with self._db_m.get_session() as session:
            result = session.execute(
                update(Employee)
                .where(
                    Employee.workspace_id == workspace_id,
                    Employee.employee_no == employee_no.strip(),
                )
                .values(is_active=False)
            )
            session.commit()
            if result.rowcount == 0:
                raise NotFoundError("employee", employee_no)

    # projects
    def add_project(
        self, workspace_id: int, project_code: str, name: str, customer_id: int
    ) -> Project:
        with self._db_m.get_session() as session:
            p = Project(
                workspace_id=workspace_id,
                project_code=project_code,
                name=name,
                customer_id=customer_id,
            )
            try:
                session.add(p)
                session.commit()
            except IntegrityError as e:
                if is_unique_violation(e):
                    raise DuplicateError("project", name) from e
                raise
            session.expunge(p)
            return p

    def get_projects(self, workspace_id: int, customer_id: int) -> list[Project]:
        with self._db_m.get_session() as session:
            return list(
                session.scalars(
                    select(Project).where(
                        Project.workspace_id == workspace_id,
                        Project.customer_id == customer_id,
                    )
                )
            )

    def update_project_name(
        self, workspace_id: int, customer_id: int, project_code: str, new_name: str
    ) -> None:
        with self._db_m.get_session() as session:
            result = session.execute(
                update(Project)
                .where(
                    Project.workspace_id == workspace_id,
                    Project.customer_id == customer_id,
                    Project.project_code == project_code.strip(),
                )
                .values(name=new_name.strip())
            )
            session.commit()
            if result.rowcount == 0:
                raise NotFoundError("Project", project_code)

    # parts
    def add_part(
        self,
        workspace_id: int,
        part_no: str,
        name: str,
        project_id: int,
        part_type: PartType,
        part_status: PartStatus,
    ) -> Part:
        with self._db_m.get_session() as session:
            part = Part(
                workspace_id=workspace_id,
                part_no=part_no,
                name=name,
                project_id=project_id,
                part_type=part_type,
                part_status=part_status,
            )
            try:
                session.add(part)
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_unique_violation(e):
                    raise DuplicateError("parts", part_no)
                raise
            session.expunge(part)
            return part

    # part_nom
    def add_part_bom(
        self,
        workspace_id: int,
        parent_no: str,
        child_no: str,
        slot: str,
        qty: int,
    ) -> PartBom:
        with self._db_m.get_session() as session:
            parent = self._find_part(workspace_id, parent_no, session)
            child = self._find_part(workspace_id, child_no, session)

            if parent == child:
                raise InvalidBomError(f"{parent} cannot contain itself")
            if self._is_descendant(workspace_id, child.id, parent.id, session):
                raise InvalidBomError(f"{child_no} already contain {parent_no} cycle")
            if parent.part_status == PartStatus.PRODUCTION:
                raise BomLockError(parent_no)

            bom = PartBom(
                workspace_id=workspace_id,
                parent_part_id=parent.id,
                child_part_id=child.id,
                slot=slot,
                qty=qty,
            )
            session.add(bom)
            try:
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_unique_violation(e):
                    raise DuplicateError("part_bom", f"{parent_no}/{slot}") from e
                raise
            session.expunge(bom)
            return bom

    def _find_part(self, workspace_id: int, part_no: str, session: Session) -> Part:
        part = session.scalar(
            select(Part).where(
                Part.workspace_id == workspace_id, Part.part_no == part_no
            )
        )
        if part is None:
            raise NotFoundError("parts", part_no)
        return part

    def _is_descendant(
        self, workspace_id: int, ancestor_id: int, target_id: int, session: Session
    ) -> bool:
        """target 是不是 ancestor 往下某一層的子料（加上去就會形成循環）"""
        stack, seen = [ancestor_id], set()
        while stack:  # 深度優先走訪 BOM 樹
            pid = stack.pop()
            if pid == target_id:
                return True
            if pid in seen:
                continue
            seen.add(pid)
            stack.extend(
                session.scalars(
                    select(PartBom.child_part_id).where(PartBom.parent_part_id == pid)
                )
            )
        return False

    def add_station(
        self,
        part_id: int,
        seq: int,
        station_name: str,
        sw_ver: str,
        retry: int,
        config: int,
        bind_conf: dict[str, Any] | None,
    ) -> Station:
        with self._db_m.get_session() as session:
            s = Station(
                part_id=part_id,
                seq=seq,
                station_name=station_name,
                allowed_sw_version=sw_ver,
                max_retry=retry,
                config=config,
                bind_conf=bind_conf,
            )
            session.add(s)
            try:
                session.commit()
            except IntegrityError as e:
                session.rollback()
                if is_unique_violation(e):
                    raise DuplicateError("station", f"{seq} {station_name}") from e
                raise
            session.expunge(s)
            return s

    def update_station_name_or_swver(
        self,
        ws_id: int,
        part_id: int,
        seq: int,
        *,
        station_name: str | None = None,
        sw_ver: str | None = None,
    ) -> None:
        values: dict[str, str] = {}
        if station_name is not None:
            values["station_name"] = station_name
        if sw_ver is not None:
            values["allowed_sw_version"] = sw_ver

        with self._db_m.get_session() as session:
            stmt = (
                update(Station)
                .where(
                    Station.part_id == part_id,
                    Station.seq == seq,
                    Station.part_id.in_(
                        select(Part.id).where(Part.workspace_id == ws_id)
                    ),
                )
                .values(**values)
            )

            result = session.execute(stmt)
            if result.rowcount == 0:
                raise NotFoundError("station", f"part_id={part_id}, seq={seq}")
            session.commit()

        def update_station_config(
            self, ws_id: int, part_id: int, seq: int, config: int
        ) -> None:
            with self._db_m.get_session() as session:
                stmt = (
                    update(Station)
                    .where(
                        Station.part_id == part_id,
                        Station.seq == seq,
                        Station.part_id.in_(
                            select(Part.id).where(Part.workspace_id == ws_id)
                        ),
                    )
                    .values(config=config)
                )

                result = session.execute(stmt)

                if result.rowcount == 0:
                    raise NotFoundError("station", f"part_id={part_id}, seq={seq}")
                session.commit()
