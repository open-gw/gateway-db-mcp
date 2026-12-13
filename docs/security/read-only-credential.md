# Read-only credential

The credential the bridge uses is `readonly_user` / `readonlypassword`. "Read-only" means the grants in `sidecar/grants/`. `ReadOnlyCredentialTest` applies those scripts to a fresh server and is the check. The bench init files were not changed.

The seeded SQL under `bench/db/` contains no `CREATE FUNCTION`, `CREATE PROCEDURE`, or `SECURITY DEFINER`. There is no definer routine in that schema for the credential to reach. The test creates one and checks the call.

## MySQL 8.0

Script: `sidecar/grants/mysql-8.0.sql`.

```sql
GRANT USAGE ON *.* TO `readonly_user`@`%`
GRANT SELECT ON `testdb`.* TO `readonly_user`@`%`
```

`FILE` and `EXECUTE` are revoked. No role is granted. MySQL 8.0 has no sequence object.

Observed against the script:

| Action | Result |
|---|---|
| `SELECT` on a table | returns the row |
| `INSERT` | ERROR 1142 |
| `CREATE TABLE` | ERROR 1142 |
| `SELECT t3_def()` where `t3_def` is `SQL SECURITY DEFINER` | ERROR 1370 |
| `SELECT NEXT VALUE FOR orders_id_seq` | ERROR 1064 (the syntax does not exist) |
| `LOAD_FILE` of a file in `secure_file_priv` | `NULL`. Root receives the bytes. |

`secure_file_priv` on the bench image is `/var/lib/mysql-files/`. `LOAD_FILE('/etc/passwd')` is `NULL` for root as well, so that path does not show the privilege.

## PostgreSQL 16

Script: `sidecar/grants/postgresql-16.sql`.

`CONNECT` on `testdb`, `USAGE` on `public`, `SELECT` on tables, and default `SELECT` on tables created later by the same role. No role membership. There is no `FILE` privilege.

`EXECUTE` on functions is granted to `PUBLIC` unless it is revoked. Revoking it `IN SCHEMA public` did not change the ACL of a function created afterwards. `ALTER DEFAULT PRIVILEGES REVOKE ALL ON FUNCTIONS FROM PUBLIC` (no schema clause) did: the function ACL was `{postgres=X/postgres}`. The script uses that form. The same revoke is applied to sequences.

Observed against the script:

| Action | Result |
|---|---|
| `SELECT` on a table created after the script | returns the row |
| `INSERT` | permission denied for table |
| `CREATE TABLE` | permission denied |
| `nextval` | permission denied for sequence |
| `SELECT t3_def()` with `SECURITY DEFINER` | permission denied for function |
| `pg_read_file('/etc/passwd')` | permission denied for function |

### Bench init is weaker

`bench/db/init-postgres.sql` grants `CONNECT`, `USAGE`, and `SELECT` only. It does not revoke `EXECUTE`. A `SECURITY DEFINER` function created under those grants, `definer_fn()`, returned `1` to `readonly_user`. Sequence `nextval`, `INSERT`, `CREATE TABLE`, and `pg_read_file` were denied. The measurement init was left as it is. A deployment that runs only that file does not have the function denial this document describes.

## MariaDB 11.4

Script: `sidecar/grants/mariadb.sql`. The bench image is `mariadb:11.4`.

```sql
GRANT USAGE ON *.* TO `readonly_user`@`%`
GRANT SELECT ON `testdb`.* TO `readonly_user`@`%`
```

`FILE` and `EXECUTE` are revoked. No role is granted. `secure_file_priv` on that image is empty, so the server will read any file the process can read when the user holds `FILE`.

Observed against the script:

| Action | Result |
|---|---|
| `SELECT` on a table | returns the row |
| `INSERT` | ERROR 1142 |
| `CREATE TABLE` | ERROR 1142 |
| `SELECT NEXT VALUE FOR orders_id_seq` | ERROR 1142, reported as `INSERT` denied on the sequence |
| `SELECT t3_def()` where `t3_def` is `SQL SECURITY DEFINER` | ERROR 1370 |
| `LOAD_FILE('/etc/passwd')` | `NULL`. Root receives the file text. |
