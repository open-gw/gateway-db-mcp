package io.github.opengw.dbmcp.server;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.github.opengw.dbmcp.H2Fixture;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

/**
 * A caller who reaches the sidecar directly, without the gateway, is refused
 * when {@code BRIDGE_SHARED_SECRET} is set.
 */
class GatewayTrustBoundaryTest {

    private static final String SECRET = "gateway-only-secret";
    private static final String DENIED =
            "{\"error\":{\"code\":\"UNAUTHORIZED\",\"message\":\"Gateway trust secret is required\"}}";
    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final HttpClient CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    private H2Fixture fx;
    private SidecarServer server;
    private String base;

    @BeforeEach
    void setUp() throws Exception {
        fx = H2Fixture.create("orders,products", 100);
        server = new SidecarServer(fx.config, fx.dataSource, 0, 4, SECRET);
        server.start();
        base = "http://127.0.0.1:" + server.getPort();
    }

    @AfterEach
    void tearDown() {
        if (server != null) server.stop();
        if (fx != null) fx.close();
    }

    @Test
    void direct_request_without_trust_secret_is_refused() throws Exception {
        HttpResponse<String> res = send("/tables", null);
        assertEquals(401, res.statusCode());
        assertEquals(DENIED, res.body());
        assertFalse(res.body().contains("orders"));
    }

    @Test
    void direct_health_without_trust_secret_is_refused() throws Exception {
        HttpResponse<String> res = send("/health", null);
        assertEquals(401, res.statusCode());
        assertEquals(DENIED, res.body());
    }

    @Test
    void wrong_trust_secret_is_refused_with_the_same_body() throws Exception {
        HttpResponse<String> res = send("/tables", "not-the-secret");
        assertEquals(401, res.statusCode());
        assertEquals(DENIED, res.body());
    }

    @Test
    void request_with_trust_secret_reaches_the_bridge() throws Exception {
        HttpResponse<String> health = send("/health", SECRET);
        assertEquals(200, health.statusCode());
        assertEquals("ok", MAPPER.readTree(health.body()).get("status").asText());

        HttpResponse<String> tables = send("/tables", SECRET);
        assertEquals(200, tables.statusCode());
        assertFalse(tables.body().contains("employees"));
    }

    private HttpResponse<String> send(String path, String secret) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(base + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (secret != null) {
            builder.header(SidecarServer.TRUST_HEADER, secret);
        }
        return CLIENT.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }
}
