"""Core behaviour without a live PostgreSQL server."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from lupaxa.postgresql_user_permissions.core import USER_ROLES_QUERY, PostgreSQLUserPermissionsFetcher, format_table


def test_format_table_includes_headers_and_cells() -> None:
    table = format_table(["User", "Role", "Privileges"], [["app", "readers", "readers, login"]])
    assert "User" in table
    assert "Role" in table
    assert "Privileges" in table
    assert "app" in table
    assert "readers" in table


def test_fetch_users_and_permissions_uses_legacy_query() -> None:
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        ("postgres", "pg_read_all_data", ["pg_read_all_data", "pg_read_all_data"]),
    ]
    fetcher = PostgreSQLUserPermissionsFetcher(username="u", password="p", hostname="h")
    fetcher.cursor = mock_cursor
    table = fetcher.fetch_users_and_permissions()
    mock_cursor.execute.assert_called_once_with(USER_ROLES_QUERY)
    assert "postgres" in table
    assert "pg_read_all_data" in table


@patch("lupaxa.postgresql_user_permissions.core.psycopg.connect")
def test_display_writes_output_file(mock_connect: MagicMock, tmp_path) -> None:
    mock_connection = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [("app", "connect", ["connect"])]
    mock_connection.cursor.return_value = mock_cursor
    mock_connect.return_value = mock_connection
    outfile = tmp_path / "permissions.txt"
    fetcher = PostgreSQLUserPermissionsFetcher(username="u", password="p", hostname="h", output=str(outfile))
    fetcher.display_users_and_permissions()
    text = outfile.read_text(encoding="utf-8")
    assert "app" in text
    assert "connect" in text
    fetcher.close_connection()
