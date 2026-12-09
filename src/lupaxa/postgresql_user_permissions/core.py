"""Connect to PostgreSQL and list users, roles, and privileges."""

from __future__ import annotations

from typing import Any, TypedDict

import psycopg
from psycopg import Connection, Cursor


class _Credentials(TypedDict):
    username: str
    password: str
    hostname: str
    port: int


USER_ROLES_QUERY = """
SELECT usename AS user, rolname AS role, array_agg(rolname) AS privileges
FROM pg_user
LEFT JOIN pg_auth_members ON pg_user.usesysid = pg_auth_members.member
LEFT JOIN pg_roles ON pg_roles.oid = pg_auth_members.roleid
GROUP BY usename, rolname
"""


def format_table(headers: list[str], rows: list[list[str]]) -> str:
    """Render headers and rows as a fixed-width ASCII table."""
    if not headers:
        return ""
    widths = [len(header) for header in headers]
    normalised: list[list[str]] = []
    for row in rows:
        cells = [str(cell) if cell is not None else "" for cell in row]
        normalised.append(cells)
        for index, cell in enumerate(cells):
            widths[index] = max(widths[index], len(cell))
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def render_row(cells: list[str]) -> str:
        padded = [cells[index].ljust(widths[index]) for index in range(len(headers))]
        return "| " + " | ".join(padded) + " |"

    lines = [border, render_row(headers), border]
    lines.extend(render_row(row) for row in normalised)
    lines.append(border)
    return "\n".join(lines)


class PostgreSQLUserPermissionsFetcher:
    """Fetch PostgreSQL users, role membership, and privileges."""

    def __init__(self, *, username: str, password: str, hostname: str, port: int = 5432, output: str | None = None) -> None:
        self.credentials: _Credentials = {
            "username": username,
            "password": password,
            "hostname": hostname,
            "port": port,
        }
        self.output = output
        self.dbh: Connection[Any] | None = None
        self.cursor: Cursor[Any] | None = None

    def connect_to_database(self) -> None:
        """Connect to the default ``postgres`` database."""
        try:
            self.dbh = psycopg.connect(
                user=self.credentials["username"],
                password=self.credentials["password"],
                host=self.credentials["hostname"],
                port=self.credentials["port"],
                dbname="postgres",
            )
            self.cursor = self.dbh.cursor()
        except psycopg.Error as err:
            raise ConnectionError(str(err)) from err

    def fetch_users_and_permissions(self) -> str:
        """Run the legacy role query and return a formatted table."""
        if self.cursor is None:
            raise RuntimeError("Not connected; call connect_to_database() first.")
        self.cursor.execute(USER_ROLES_QUERY)
        results = self.cursor.fetchall()
        rows: list[list[str]] = []
        for row in results:
            privileges = row[2]
            if privileges is None:
                privilege_text = ""
            elif isinstance(privileges, list):
                privilege_text = ", ".join(str(item) for item in privileges if item is not None)
            else:
                privilege_text = str(privileges)
            rows.append([str(row[0]), str(row[1]) if row[1] is not None else "", privilege_text])
        return format_table(["User", "Role", "Privileges"], rows)

    def display_users_and_permissions(self) -> str:
        """Connect, fetch roles, and print or write the table."""
        self.connect_to_database()
        table = self.fetch_users_and_permissions()
        if self.output:
            with open(self.output, "w", encoding="utf-8") as outfile:
                outfile.write(table + "\n")
        else:
            print(table)
        return table

    def close_connection(self) -> None:
        """Close the cursor and connection."""
        if self.cursor is not None:
            self.cursor.close()
            self.cursor = None
        if self.dbh is not None:
            self.dbh.close()
            self.dbh = None
