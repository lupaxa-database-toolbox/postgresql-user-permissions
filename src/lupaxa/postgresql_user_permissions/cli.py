"""Command-line interface for PostgreSQL user permissions."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from lupaxa.postgresql_user_permissions.core import PostgreSQLUserPermissionsFetcher


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch PostgreSQL database users and their permissions.")
    parser.add_argument("--username", required=True, help="Username for the PostgreSQL database")
    parser.add_argument("--password", required=True, help="Password for the PostgreSQL database")
    parser.add_argument("--hostname", required=True, help="Hostname of the PostgreSQL database server")
    parser.add_argument("--port", type=int, default=5432, help="Port number for the PostgreSQL database server (default: 5432)")
    parser.add_argument("--output", help="Output filename (optional, if not provided will print to screen)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    args = _parser().parse_args(list(argv) if argv is not None else None)
    fetcher = PostgreSQLUserPermissionsFetcher(
        username=args.username,
        password=args.password,
        hostname=args.hostname,
        port=args.port,
        output=args.output,
    )
    try:
        fetcher.display_users_and_permissions()
    except (ConnectionError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    finally:
        fetcher.close_connection()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
