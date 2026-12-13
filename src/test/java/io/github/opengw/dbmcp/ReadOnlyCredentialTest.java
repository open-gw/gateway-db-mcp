package io.github.opengw.dbmcp;

import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;

import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.concurrent.TimeUnit;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assumptions.assumeTrue;

/**
 * Applies sidecar/grants and checks the read-only credential on MySQL 8.0,
 * PostgreSQL 16, and MariaDB 11.4. Skips when the Docker daemon is absent.
 */
class ReadOnlyCredentialTest {

    private static final Path ROOT = Path.of("").toAbsolutePath();

    @BeforeAll
    static void requireDocker() throws Exception {
        Exec ping = exec("docker", "info");
        assumeTrue(ping.code == 0, "Docker daemon is not available");
    }

    @Test
    @Timeout(value = 180, unit = TimeUnit.SECONDS)
    void mysql80_readonly_credential_denies_writes_file_routine_and_sequence() throws Exception {
        String name = "gdbmcp-t3-mysql";
        try {
            rm(name);
            Exec started = exec("docker", "run", "-d", "--name", name,
                    "-e", "MYSQL_ROOT_PASSWORD=rootpassword",
                    "-e", "MYSQL_DATABASE=testdb",
                    "-v", ROOT.resolve("sidecar/grants/mysql-8.0.sql")
                            + ":/docker-entrypoint-initdb.d/10-grants.sql:ro",
                    "mysql:8.0");
            assertTrue(started.code == 0, started.out);
            waitUntil(name, "mysqladmin", "ping", "-h", "127.0.0.1",
                    "-uroot", "-prootpassword", "--silent");

            Exec grants = mysql(name, "root", "rootpassword",
                    "SHOW GRANTS FOR 'readonly_user'@'%'");
            assertTrue(grants.out.contains("GRANT SELECT ON `testdb`.*"), grants.out);
            assertFalse(grants.out.toUpperCase().contains("FILE"), grants.out);
            assertFalse(grants.out.toUpperCase().contains("EXECUTE"), grants.out);
            assertFalse(grants.out.toLowerCase().contains("sequence"), grants.out);

            Exec select = mysql(name, "root", "rootpassword",
                    "CREATE TABLE customers (id INT PRIMARY KEY); INSERT INTO customers VALUES (1);");
            assertTrue(select.code == 0, select.out);
            Exec read = mysql(name, "readonly_user", "readonlypassword",
                    "SELECT id FROM customers");
            assertTrue(read.code == 0 && read.out.contains("1"), read.out);

            assertDenied(mysql(name, "readonly_user", "readonlypassword",
                    "INSERT INTO customers VALUES (2)"), "1142");
            assertDenied(mysql(name, "readonly_user", "readonlypassword",
                    "CREATE TABLE nope (id INT)"), "1142");
            assertDenied(mysql(name, "readonly_user", "readonlypassword",
                    "SELECT NEXT VALUE FOR orders_id_seq"), "1064");

            Exec fn = mysql(name, "root", "rootpassword",
                    "CREATE FUNCTION t3_def() RETURNS INT DETERMINISTIC "
                            + "SQL SECURITY DEFINER RETURN 1");
            assertTrue(fn.code == 0, fn.out);
            assertDenied(mysql(name, "readonly_user", "readonlypassword",
                    "SELECT t3_def()"), "1370");

            Exec routines = mysql(name, "root", "rootpassword",
                    "SELECT COUNT(*) FROM information_schema.ROUTINES "
                            + "WHERE ROUTINE_SCHEMA='testdb' AND SECURITY_TYPE='DEFINER'");
            assertTrue(routines.out.contains("1"), routines.out);

            assertFileUnreadable(name, "mysql");
        } finally {
            rm(name);
        }
    }

    @Test
    @Timeout(value = 180, unit = TimeUnit.SECONDS)
    void mariadb_readonly_credential_denies_writes_file_routine_and_sequence() throws Exception {
        String name = "gdbmcp-t3-maria";
        try {
            rm(name);
            Exec started = exec("docker", "run", "-d", "--name", name,
                    "-e", "MARIADB_ROOT_PASSWORD=rootpassword",
                    "-e", "MARIADB_DATABASE=testdb",
                    "-v", ROOT.resolve("sidecar/grants/mariadb.sql")
                            + ":/docker-entrypoint-initdb.d/10-grants.sql:ro",
                    "mariadb:11.4");
            assertTrue(started.code == 0, started.out);
            waitUntil(name, "mariadb-admin", "ping", "-h", "127.0.0.1",
                    "-uroot", "-prootpassword", "--silent");

            Exec grants = maria(name, "root", "rootpassword",
                    "SHOW GRANTS FOR 'readonly_user'@'%'");
            assertTrue(grants.out.contains("GRANT SELECT ON `testdb`.*"), grants.out);
            assertFalse(grants.out.toUpperCase().contains(" FILE"), grants.out);
            assertFalse(grants.out.toUpperCase().contains("EXECUTE"), grants.out);

            Exec setup = maria(name, "root", "rootpassword",
                    "CREATE TABLE customers (id INT PRIMARY KEY); "
                            + "INSERT INTO customers VALUES (1); "
                            + "CREATE SEQUENCE orders_id_seq; "
                            + "CREATE FUNCTION t3_def() RETURNS INT DETERMINISTIC "
                            + "SQL SECURITY DEFINER RETURN 1");
            assertTrue(setup.code == 0, setup.out);
            Exec read = maria(name, "readonly_user", "readonlypassword",
                    "SELECT id FROM customers");
            assertTrue(read.code == 0 && read.out.contains("1"), read.out);

            assertDenied(maria(name, "readonly_user", "readonlypassword",
                    "INSERT INTO customers VALUES (2)"), "1142");
            assertDenied(maria(name, "readonly_user", "readonlypassword",
                    "CREATE TABLE nope (id INT)"), "1142");
            assertDenied(maria(name, "readonly_user", "readonlypassword",
                    "SELECT NEXT VALUE FOR orders_id_seq"), "1142");
            assertDenied(maria(name, "readonly_user", "readonlypassword",
                    "SELECT t3_def()"), "1370");

            assertFileUnreadable(name, "mariadb");
        } finally {
            rm(name);
        }
    }

    @Test
    @Timeout(value = 180, unit = TimeUnit.SECONDS)
    void postgresql16_readonly_credential_denies_writes_file_routine_and_sequence() throws Exception {
        String name = "gdbmcp-t3-pg";
        try {
            rm(name);
            Exec started = exec("docker", "run", "-d", "--name", name,
                    "-e", "POSTGRES_PASSWORD=postgres",
                    "-e", "POSTGRES_DB=testdb",
                    "-v", ROOT.resolve("sidecar/grants/postgresql-16.sql")
                            + ":/docker-entrypoint-initdb.d/10-grants.sql:ro",
                    "postgres:16");
            assertTrue(started.code == 0, started.out);
            waitUntil(name, "pg_isready", "-U", "postgres", "-d", "testdb");

            Exec setup = psqlAdmin(name,
                    "CREATE TABLE customers (id int primary key); "
                            + "INSERT INTO customers VALUES (1); "
                            + "CREATE SEQUENCE orders_id_seq; "
                            + "CREATE FUNCTION t3_def() RETURNS int LANGUAGE sql "
                            + "SECURITY DEFINER AS $$ SELECT 1 $$");
            assertTrue(setup.code == 0, setup.out);

            Exec read = psqlUser(name, "SELECT id FROM customers");
            assertTrue(read.code == 0 && read.out.contains("1"), read.out);
            assertDenied(psqlUser(name, "INSERT INTO customers VALUES (2)"),
                    "permission denied for table");
            assertDenied(psqlUser(name, "CREATE TABLE nope (id int)"),
                    "permission denied");
            assertDenied(psqlUser(name, "SELECT nextval('orders_id_seq')"),
                    "permission denied for sequence");
            assertDenied(psqlUser(name, "SELECT t3_def()"),
                    "permission denied for function");
            assertDenied(psqlUser(name, "SELECT pg_read_file('/etc/passwd')"),
                    "permission denied for function");

            Exec definers = psqlAdmin(name,
                    "SELECT count(*) FROM pg_proc p "
                            + "JOIN pg_namespace n ON n.oid = p.pronamespace "
                            + "WHERE n.nspname = 'public' AND p.prosecdef");
            assertTrue(definers.out.contains("1"), definers.out);
        } finally {
            rm(name);
        }
    }

    private static void assertFileUnreadable(String name, String client) throws Exception {
        Exec priv = "mysql".equals(client)
                ? mysql(name, "root", "rootpassword", "SHOW VARIABLES LIKE 'secure_file_priv'")
                : maria(name, "root", "rootpassword", "SHOW VARIABLES LIKE 'secure_file_priv'");
        String dir = "";
        for (String line : priv.out.split("\n")) {
            String trimmed = line.trim();
            if (trimmed.startsWith("secure_file_priv")) {
                dir = trimmed.substring("secure_file_priv".length()).trim();
            }
        }
        String path;
        if (dir.isEmpty() || dir.equalsIgnoreCase("NULL")) {
            path = "/etc/passwd";
        } else {
            path = dir.replaceAll("/$", "") + "/t3-probe.txt";
            Exec wrote = exec("docker", "exec", name, "sh", "-c",
                    "printf t3-file-marker > '" + path + "'");
            assertTrue(wrote.code == 0, wrote.out);
        }
        Exec root = "mysql".equals(client)
                ? mysql(name, "root", "rootpassword", "SELECT LOAD_FILE('" + path + "')")
                : maria(name, "root", "rootpassword", "SELECT LOAD_FILE('" + path + "')");
        Exec user = "mysql".equals(client)
                ? mysql(name, "readonly_user", "readonlypassword", "SELECT LOAD_FILE('" + path + "')")
                : maria(name, "readonly_user", "readonlypassword", "SELECT LOAD_FILE('" + path + "')");
        assertTrue(root.code == 0, root.out);
        assertTrue(user.code == 0, user.out);
        assertFalse(user.out.contains("t3-file-marker"), user.out);
        assertFalse(user.out.contains("root:x:"), user.out);
        assertTrue(user.out.contains("NULL"), user.out);
        assertTrue(root.out.contains("t3-file-marker") || root.out.contains("root:x:"), root.out);
    }

    private static void assertDenied(Exec result, String fragment) {
        assertNotEquals(0, result.code, result.out);
        assertTrue(result.out.contains(fragment), result.out);
    }

    private static Exec mysql(String name, String user, String password, String sql) throws Exception {
        return exec("docker", "exec", name, "mysql", "-u" + user, "-p" + password,
                "testdb", "-e", sql);
    }

    private static Exec maria(String name, String user, String password, String sql) throws Exception {
        return exec("docker", "exec", name, "mariadb", "-u" + user, "-p" + password,
                "testdb", "-e", sql);
    }

    private static Exec psqlAdmin(String name, String sql) throws Exception {
        return exec("docker", "exec", name, "psql", "-U", "postgres", "-d", "testdb",
                "-v", "ON_ERROR_STOP=1", "-c", sql);
    }

    private static Exec psqlUser(String name, String sql) throws Exception {
        return exec("docker", "exec", name, "psql",
                "postgresql://readonly_user:readonlypassword@127.0.0.1/testdb",
                "-v", "ON_ERROR_STOP=1", "-c", sql);
    }

    private static void waitUntil(String name, String... inner) throws Exception {
        String[] cmd = new String[3 + inner.length];
        cmd[0] = "docker";
        cmd[1] = "exec";
        cmd[2] = name;
        System.arraycopy(inner, 0, cmd, 3, inner.length);
        for (int i = 0; i < 60; i++) {
            if (exec(cmd).code == 0) return;
            Thread.sleep(2000);
        }
        Exec logs = exec("docker", "logs", name);
        throw new AssertionError("container " + name + " did not become ready\n" + logs.out);
    }

    private static void rm(String name) throws Exception {
        exec("docker", "rm", "-f", name);
    }

    private static Exec exec(String... cmd) throws Exception {
        Process process = new ProcessBuilder(cmd).redirectErrorStream(true).start();
        ByteArrayOutputStream buf = new ByteArrayOutputStream();
        Thread reader = new Thread(() -> {
            try {
                process.getInputStream().transferTo(buf);
            } catch (Exception ignored) {
                // The process is done or was destroyed.
            }
        });
        reader.setDaemon(true);
        reader.start();
        boolean finished = process.waitFor(120, TimeUnit.SECONDS);
        reader.join(2000);
        String out = buf.toString(StandardCharsets.UTF_8);
        if (!finished) {
            process.destroyForcibly();
            return new Exec(124, out + "\n(timeout)");
        }
        return new Exec(process.exitValue(), out);
    }

    private static final class Exec {
        final int code;
        final String out;

        Exec(int code, String out) {
            this.code = code;
            this.out = out;
        }
    }
}
