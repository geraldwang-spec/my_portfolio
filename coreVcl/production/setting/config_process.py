from production.db_errors import is_fk_violation, is_unique_violation
from production.errors import DuplicateError, InUseError, NotFoundError
from production.modules import Customer, Employee, Workspace
from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError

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
