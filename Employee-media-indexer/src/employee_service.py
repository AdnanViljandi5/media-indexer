from abc import ABC, abstractmethod
from dataclasses import dataclass
import csv
from functools import lru_cache
from pathlib import Path

from src.db import BASE_DIR, get_connection


SEED_FILE_PATH = BASE_DIR / "data" / "employees_seed.csv"


@dataclass(frozen=True)
class Employee:
    id: int | None
    full_name: str
    work_email: str
    department: str


class EmployeeService(ABC):
    """Abstraction point for employee directory integrations."""

    @abstractmethod
    def ensure_seed_data(self) -> None:
        """Ensure employee data is available to the app."""

    @abstractmethod
    def search_by_full_name(self, query: str) -> list[Employee]:
        """Search employees by full name."""

    @abstractmethod
    def search_by_work_email(self, query: str) -> list[Employee]:
        """Search employees by work email."""

    @abstractmethod
    def search(self, query: str) -> list[Employee]:
        """Search employees by full name or work email."""


class CsvSQLiteEmployeeService(EmployeeService):
    """Simple CSV-to-SQLite employee service for local prototype use."""

    def __init__(self, seed_file_path: Path = SEED_FILE_PATH) -> None:
        self.seed_file_path = seed_file_path

    def ensure_seed_data(self) -> None:
        employees = self._load_seed_employees()
        with get_connection() as connection:
            connection.executemany(
                """
                INSERT OR IGNORE INTO employees (full_name, work_email, department)
                VALUES (?, ?, ?)
                """,
                [
                    (employee.full_name, employee.work_email, employee.department)
                    for employee in employees
                ],
            )

    def search_by_full_name(self, query: str) -> list[Employee]:
        return self._search(column_name="full_name", query=query)

    def search_by_work_email(self, query: str) -> list[Employee]:
        return self._search(column_name="work_email", query=query)

    def search(self, query: str) -> list[Employee]:
        if not query.strip():
            return []

        combined_results: dict[int, Employee] = {}

        for employee in self.search_by_full_name(query):
            if employee.id is not None:
                combined_results[employee.id] = employee

        for employee in self.search_by_work_email(query):
            if employee.id is not None:
                combined_results[employee.id] = employee

        return sorted(combined_results.values(), key=lambda employee: employee.full_name)

    def _load_seed_employees(self) -> list[Employee]:
        if not self.seed_file_path.exists():
            raise FileNotFoundError(
                f"Employee seed file not found: {self.seed_file_path}"
            )

        return list(
            _load_seed_employees_from_csv(
                seed_file_path=str(self.seed_file_path),
                modified_time_ns=self.seed_file_path.stat().st_mtime_ns,
            )
        )

    def _search(self, column_name: str, query: str) -> list[Employee]:
        normalized_query = query.strip().lower()
        if not normalized_query:
            return []

        search_term = f"%{normalized_query}%"
        with get_connection() as connection:
            rows = connection.execute(
                f"""
                SELECT id, full_name, work_email, department
                FROM employees
                WHERE LOWER({column_name}) LIKE ?
                ORDER BY full_name
                """,
                (search_term,),
            ).fetchall()

        return [self._build_employee(row) for row in rows]

    def _build_employee(self, row) -> Employee:
        return Employee(
            id=row["id"],
            full_name=row["full_name"],
            work_email=row["work_email"],
            department=row["department"],
        )


@lru_cache(maxsize=4)
def _load_seed_employees_from_csv(
    seed_file_path: str,
    modified_time_ns: int,
) -> tuple[Employee, ...]:
    """Cache parsed seed data until the CSV file changes on disk."""
    del modified_time_ns

    path = Path(seed_file_path)
    with path.open(mode="r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        return tuple(
            Employee(
                id=None,
                full_name=row["full_name"].strip(),
                work_email=row["work_email"].strip().lower(),
                department=row["department"].strip(),
            )
            for row in reader
            if row["full_name"].strip() and row["work_email"].strip()
        )
