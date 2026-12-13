-- Read-only credential for MariaDB.
-- The bench image is mariadb:11.4. Same shape as MySQL: SELECT on testdb,
-- no role, and FILE and EXECUTE removed. NEXT VALUE FOR a sequence is an
-- INSERT against the sequence, which SELECT does not grant.

CREATE USER IF NOT EXISTS 'readonly_user'@'%' IDENTIFIED BY 'readonlypassword';
GRANT SELECT ON testdb.* TO 'readonly_user'@'%';

REVOKE FILE ON *.* FROM 'readonly_user'@'%';
REVOKE EXECUTE ON testdb.* FROM 'readonly_user'@'%';
