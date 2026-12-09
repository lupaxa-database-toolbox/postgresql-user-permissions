<p align="center">
  <a href="https://github.com/lupaxa-database-toolbox">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/organisations/database-toolbox/readme-logo.png" alt="Database Toolbox" />
  </a>
</p>

<h1 align="center">PostgreSQL User Permissions</h1>

PostgreSQL User Permissions lists database users and the roles granted to them. It connects to the `postgres` database and reads `pg_user`, `pg_auth_members`, and `pg_roles`.

The PyPI name is `lupaxa-postgresql-user-permissions`. The import path is `lupaxa.postgresql_user_permissions`. The console script is `postgresql-user-permissions`.

## Install

```bash
pip install lupaxa-postgresql-user-permissions
```

Requires Python 3.11 or newer.

## Examples

Print every user. `--port` defaults to `5432`. The login needs permission to read the role catalogues.

```bash
postgresql-user-permissions \
  --username postgres \
  --password secret \
  --hostname db.example.com
```

Write the same list to a file:

```bash
postgresql-user-permissions \
  --username postgres \
  --password secret \
  --hostname db.example.com \
  --port 5432 \
  --output users.txt
```

A report looks like this:

```text
+----------+--------------+------------------+
| User     | Role         | Privileges       |
+----------+--------------+------------------+
| app      | app_read     | app_read         |
| postgres |              |                  |
+----------+--------------+------------------+
```

The tool does not take a `--database` flag. It always connects to the `postgres` database. Table grants from `information_schema` are not listed. Omit `--output` to print to the terminal.

<a href="https://github.com/the-lupaxa-project">
  <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/components/footer-for-child-orgs.svg" alt="The Lupaxa Project Footer" width="100%" />
</a>
