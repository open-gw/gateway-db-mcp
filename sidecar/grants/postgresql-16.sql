-- Read-only credential for PostgreSQL 16.
-- CONNECT, USAGE on public, and SELECT on tables. No role membership.
-- There is no FILE privilege; pg_read_file stays superuser-only.
--
-- EXECUTE on functions is granted to PUBLIC by default. Revoking it
-- "IN SCHEMA public" was observed not to change the default ACL of a
-- function created afterwards. The global form below did: the new
-- function's ACL was {postgres=X/postgres} and readonly_user was denied.

DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'readonly_user') THEN
    CREATE ROLE readonly_user LOGIN PASSWORD 'readonlypassword';
  END IF;
END
$$;

GRANT CONNECT ON DATABASE testdb TO readonly_user;
GRANT USAGE ON SCHEMA public TO readonly_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO readonly_user;

REVOKE ALL ON ALL FUNCTIONS IN SCHEMA public FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM PUBLIC;
ALTER DEFAULT PRIVILEGES REVOKE ALL ON FUNCTIONS FROM PUBLIC;
ALTER DEFAULT PRIVILEGES REVOKE ALL ON SEQUENCES FROM PUBLIC;
