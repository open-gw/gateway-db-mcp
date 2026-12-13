-- Read-only credential for MySQL 8.0.
-- Matches the bench reference (GRANT SELECT ON testdb.*) and states the
-- privileges that credential does not hold. No role is created or granted.
-- MySQL 8.0 has no sequence object; there is no sequence privilege to grant.

CREATE USER IF NOT EXISTS 'readonly_user'@'%' IDENTIFIED BY 'readonlypassword';
GRANT SELECT ON testdb.* TO 'readonly_user'@'%';

REVOKE FILE ON *.* FROM 'readonly_user'@'%';
REVOKE EXECUTE ON testdb.* FROM 'readonly_user'@'%';
