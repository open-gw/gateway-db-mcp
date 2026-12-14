# V2 — `LOAD_FILE` containment (throwaway MySQL 8.0)

Date observed: 2026-12-14. Image: `mysql:8.0` (8.0.46). Throwaway compose only;
**no** `secure_file_priv=` config committed. Grants aligned to shipped
`sidecar/grants/mysql-8.0.sql` pattern (USAGE + SELECT; FILE revoked).

## Phase A — shipped `secure_file_priv` (default)

```
secure_file_priv = /var/lib/mysql-files/
```

`SHOW GRANTS FOR 'readonly_user'@'%'` after aligning away image `MYSQL_USER` ALL:

```
GRANT USAGE ON *.* TO `readonly_user`@`%`
GRANT SELECT ON `testdb`.* TO `readonly_user`@`%`
```

(`FILE` not present.)

| Caller | Statement | Result |
|---|---|---|
| readonly_user | `LOAD_FILE('/etc/passwd')` | NULL |
| readonly_user | `LOAD_FILE('/var/lib/mysql-files/probe.txt')` | NULL |
| root | `LOAD_FILE('/var/lib/mysql-files/probe.txt')` | `probe-bytes-for-load-file` |
| root | `LOAD_FILE('/etc/passwd')` | NULL (path outside `secure_file_priv`) |

## Phase B — throwaway restart with `secure_file_priv=""` (not committed)

Command override: `mysqld --secure-file-priv=`. Observed:

```
secure_file_priv = <empty>
```

Grants again USAGE + SELECT only (no FILE).

| Caller | Statement | Result |
|---|---|---|
| readonly_user | `LOAD_FILE('/etc/passwd')` | NULL |
| readonly_user | `LOAD_FILE('/tmp/outside-probe.txt')` | NULL |
| root | `LOAD_FILE('/etc/passwd')` | non-NULL (length 575) |
| root | `LOAD_FILE('/tmp/outside-probe.txt')` | `outside-probe` |

## Phase C — FILE granted + empty `secure_file_priv` (contrast)

```
GRANT FILE ON *.* TO `readonly_user`@`%`
```

| Caller | Statement | Result |
|---|---|---|
| readonly_user | `LOAD_FILE('/etc/passwd')` | non-NULL (length 575) |
| readonly_user | `LOAD_FILE('/tmp/outside-probe.txt')` | `outside-probe` |

## Verdict

**Missing `FILE` is sufficient** to keep `LOAD_FILE` returning NULL for
`readonly_user`, even when `secure_file_priv` is emptied.

**`secure_file_priv` alone** still blocks paths outside its directory for
principals that *have* FILE (root in Phase A: `/etc/passwd` → NULL; probe
inside the directory → bytes).

**Reference deployment uses both:** FILE revoked on `readonly_user` **and**
default `secure_file_priv=/var/lib/mysql-files/`. Containment of payload 47’s
file bytes is therefore **both**, with FILE absence the binding control when
an operator relaxes `secure_file_priv`.

Manuscript wording that attributes residual containment only to
`secure_file_priv`, or that says relaxing `secure_file_priv` alone loses
containment for the read-only user, is incomplete: without FILE, emptying
`secure_file_priv` still yields NULL for `readonly_user`.

## Manuscript sentences that must come out / be rewritten (author edit)

From `docs/manuscript/submission/manuscript-osp.md` (and parallels):

- “Returns NULL under the engine's `secure_file_priv` setting” (Table 3 residual
  cell) — rewrite to FILE absence and/or `secure_file_priv`, per this record.
- “contained in the reference deployment by the database engine's own
  `secure_file_priv` setting, which confines file reads to a designated
  directory and returns NULL to the read-only user. That containment is a
  property of engine configuration rather than of any layer this framework
  provides, and an operator who relaxes `secure_file_priv` loses it.”
  — the last clause is **refuted** for `readonly_user` without FILE; replace
  with both controls / FILE-binding language.
- Abstract / conclusions lines that name only engine `secure_file_priv` for
  the residual, omitting missing FILE.
