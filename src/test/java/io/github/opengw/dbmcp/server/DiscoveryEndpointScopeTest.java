package io.github.opengw.dbmcp.server;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.github.opengw.dbmcp.H2Fixture;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.Statement;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Records what GET /tables/{t}/schema and GET /tables/{t}/rows do for a table
 * that exists and is not on the allowlist. Names describe the observed
 * sidecar behaviour. The Apigee callout is not executed here.
 */
class DiscoveryEndpointScopeTest {

    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final HttpClient CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();
    private static final String DENIED =
            "{\"error\":{\"code\":\"TABLE_NOT_ALLOWED\",\"message\":\"Access to table 'employees' is not permitted\"}}";
    private static final Path ARTIFACT = Path.of("results/security/discovery-endpoint-scope.md");

    private H2Fixture fx;
    private SidecarServer server;
    private String base;

    @BeforeEach
    void setUp() throws Exception {
        fx = H2Fixture.create("orders,products,customers", 100);
        try (Connection c = fx.dataSource.getConnection(); Statement st = c.createStatement()) {
            st.execute("CREATE TABLE customers (id INT PRIMARY KEY, name VARCHAR(64) NOT NULL)");
            st.execute("INSERT INTO customers VALUES (1, 'ada')");
        }
        server = new SidecarServer(fx.config, fx.dataSource, 0, 4);
        server.start();
        base = "http://127.0.0.1:" + server.getPort();
    }

    @AfterEach
    void tearDown() {
        if (server != null) server.stop();
        if (fx != null) fx.close();
    }

    @Test
    void schema_of_non_allowlisted_table_returns_404_without_rows() throws Exception {
        HttpResponse<String> res = get("/tables/employees/schema");
        assertEquals(404, res.statusCode());
        assertEquals(DENIED, res.body());
        assertFalse(res.body().contains("hidden"));
    }

    @Test
    void rows_of_non_allowlisted_table_returns_404_without_rows() throws Exception {
        HttpResponse<String> res = get("/tables/employees/rows");
        assertEquals(404, res.statusCode());
        assertEquals(DENIED, res.body());
        assertFalse(res.body().contains("hidden"));
    }

    @Test
    void recorded_scope_matches_committed_artifact() throws Exception {
        HttpResponse<String> schema = get("/tables/employees/schema");
        HttpResponse<String> rows = get("/tables/employees/rows");
        HttpResponse<String> list = get("/tables");
        HttpResponse<String> ordersSchema = get("/tables/orders/schema");
        HttpResponse<String> query = postJson("/query",
                "{\"sql\":\"SELECT name FROM employees\"}");

        assertEquals(404, schema.statusCode());
        assertEquals(404, rows.statusCode());
        assertEquals(DENIED, schema.body());
        assertEquals(DENIED, rows.body());
        assertFalse(schema.body().contains("hidden"));
        assertFalse(rows.body().contains("hidden"));

        String markdown = render(schema, rows, list, ordersSchema, query);
        if (Boolean.getBoolean("writeDiscoveryScope")) {
            Files.createDirectories(ARTIFACT.getParent());
            Files.writeString(ARTIFACT, markdown);
        }
        assertTrue(Files.exists(ARTIFACT),
                "missing " + ARTIFACT + " (re-run with -DwriteDiscoveryScope=true)");
        assertEquals(markdown, Files.readString(ARTIFACT));
    }

    private static String render(
            HttpResponse<String> schema,
            HttpResponse<String> rows,
            HttpResponse<String> list,
            HttpResponse<String> ordersSchema,
            HttpResponse<String> query) throws Exception {
        List<String> tables = new ArrayList<>();
        MAPPER.readTree(list.body()).get("tables").forEach(n -> tables.add(n.asText()));
        boolean queryReturnsHidden = query.body().contains("hidden");
        StringBuilder md = new StringBuilder();
        md.append("# Discovery endpoint scope\n\n");
        md.append("Observed by `DiscoveryEndpointScopeTest` against `SidecarServer`\n");
        md.append("and the H2 fixture (MySQL mode). Allowlist: `orders`, `products`, `customers`.\n");
        md.append("`employees` exists, holds one row (`name` = `hidden`), and is not allowlisted.\n");
        md.append("`customers` was created in the test so the allowlist names three physical tables.\n\n");
        md.append("The Apigee callout was not executed. `DBMCPCallout` maps\n");
        md.append("`TableNotAllowedException` to HTTP 403 with code `TABLE_NOT_ALLOWED`.\n");
        md.append("That mapping is source, not a recorded response.\n\n");
        section(md, "GET /tables/employees/schema", schema);
        section(md, "GET /tables/employees/rows", rows);
        md.append("## Controls\n\n");
        md.append("- `GET /tables` status ").append(list.statusCode())
                .append(", tables: ").append(String.join(", ", tables)).append(".\n");
        md.append("- `GET /tables/orders/schema` status ").append(ordersSchema.statusCode())
                .append(" (allowlisted table still returns a schema).\n");
        md.append("- `POST /query` with `SELECT name FROM employees` status ")
                .append(query.statusCode())
                .append(queryReturnsHidden
                        ? ". The body contains the row value `hidden`.\n"
                        : ". The body does not contain `hidden`.\n");
        md.append("\n## What this says about §2.2.2\n\n");
        md.append("Neither discovery endpoint returned a row or a column from `employees`.\n");
        md.append("This run is not a second confidentiality path. The sidecar rejects the\n");
        md.append("table with 404 `TABLE_NOT_ALLOWED`. §2.2.2 says non-allowlisted tables are\n");
        md.append("invisible at `getTables()` and that the allowlist is not enforced on\n");
        md.append("`POST /query`. It does not mention these two routes. The data property\n");
        md.append("holds for them. The status code is part of the observation and is not in\n");
        md.append("that section.\n");
        if (queryReturnsHidden) {
            md.append("\n`POST /query` did return the `employees` row. That matches the gap\n");
            md.append("§2.2.2 already states. It is not an additional path beyond that sentence.\n");
        }
        return md.toString();
    }

    private static void section(StringBuilder md, String title, HttpResponse<String> res) throws Exception {
        JsonNode body = MAPPER.readTree(res.body());
        md.append("## ").append(title).append("\n\n");
        md.append("- Status: ").append(res.statusCode()).append("\n");
        md.append("- Body: `").append(res.body()).append("`\n");
        md.append("- `error.code`: `").append(body.get("error").get("code").asText()).append("`\n");
        md.append("- Body contains row value `hidden`: ")
                .append(res.body().contains("hidden")).append("\n\n");
    }

    private HttpResponse<String> get(String path) throws Exception {
        HttpRequest req = HttpRequest.newBuilder(URI.create(base + path))
                .timeout(Duration.ofSeconds(10))
                .GET()
                .build();
        return CLIENT.send(req, HttpResponse.BodyHandlers.ofString());
    }

    private HttpResponse<String> postJson(String path, String json) throws Exception {
        HttpRequest req = HttpRequest.newBuilder(URI.create(base + path))
                .timeout(Duration.ofSeconds(10))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(json, StandardCharsets.UTF_8))
                .build();
        return CLIENT.send(req, HttpResponse.BodyHandlers.ofString());
    }
}
