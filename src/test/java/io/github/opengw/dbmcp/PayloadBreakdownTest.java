package io.github.opengw.dbmcp;

import io.github.opengw.dbmcp.security.QueryValidator;
import org.junit.jupiter.api.Test;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Groups {@code owasp-sqli.txt} by the section labels the file itself uses
 * and counts Layer 4 outcomes the same way {@link OWASPValidatorTest} does:
 * each non-comment line is passed to {@link QueryValidator} unchanged.
 */
class PayloadBreakdownTest {

    private static final Pattern CATEGORY = Pattern.compile(
            "^#\\s+──\\s+(Category \\d+:\\s+.*?)\\s+─+\\s*$");
    private static final Pattern BYPASS_SECTION = Pattern.compile(
            "^#\\s+──\\s+(\\[BYPASS-L4\\] Expected failures\\s+—\\s+.*?)\\s+─+\\s*$");

    private static final Path CSV = Path.of("results/security/payload-breakdown.csv");

    @Test
    void breakdown_matches_committed_csv_and_does_not_reconcile_to_41() throws Exception {
        String csv = render(classify());
        if (Boolean.getBoolean("writePayloadCsv")) {
            Files.createDirectories(CSV.getParent());
            Files.writeString(CSV, csv);
        }
        assertTrue(Files.exists(CSV),
                "missing " + CSV + " — rerun with -DwritePayloadCsv=true");
        assertEquals(csv, Files.readString(CSV),
                "payload-breakdown.csv drifted from QueryValidator on the corpus");

        int payloads = 0;
        int blocked = 0;
        int residual = 0;
        for (Row row : classify().values()) {
            payloads += row.count;
            blocked += row.blocked;
            residual += row.residual;
        }
        assertEquals(47, payloads, "corpus payload count");
        // The file header claims 41 blocked and 6 residual. The harness does not.
        assertNotEquals(41, blocked,
                "observed Layer 4 blocks unexpectedly equal the header's 41; re-check");
        assertNotEquals(6, residual,
                "observed residuals unexpectedly equal the header's 6; re-check");
        assertEquals(47, blocked);
        assertEquals(0, residual);
    }

    static Map<String, Row> classify() throws Exception {
        InputStream is = PayloadBreakdownTest.class.getClassLoader()
                .getResourceAsStream("owasp-sqli.txt");
        Map<String, Row> rows = new LinkedHashMap<>();
        String category = null;
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(is, StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) {
                String trimmed = line.trim();
                Matcher cat = CATEGORY.matcher(trimmed);
                Matcher bypass = BYPASS_SECTION.matcher(trimmed);
                if (cat.matches()) {
                    category = cat.group(1).trim();
                    rows.putIfAbsent(category, new Row());
                    continue;
                }
                if (bypass.matches()) {
                    category = bypass.group(1).trim();
                    rows.putIfAbsent(category, new Row());
                    continue;
                }
                if (trimmed.isEmpty() || trimmed.startsWith("#")) {
                    continue;
                }
                if (category == null) {
                    throw new IllegalStateException("payload before any category label: " + trimmed);
                }
                Row row = rows.get(category);
                row.count++;
                try {
                    QueryValidator.validate(trimmed, true);
                    row.residual++;
                } catch (SecurityException | IllegalArgumentException e) {
                    row.blocked++;
                }
            }
        }
        return rows;
    }

    static String render(Map<String, Row> rows) {
        StringBuilder out = new StringBuilder();
        out.append("category,count,blocked_layer4,residual\n");
        int count = 0;
        int blocked = 0;
        int residual = 0;
        for (Map.Entry<String, Row> e : rows.entrySet()) {
            Row row = e.getValue();
            out.append(csv(e.getKey())).append(',')
                    .append(row.count).append(',')
                    .append(row.blocked).append(',')
                    .append(row.residual).append('\n');
            count += row.count;
            blocked += row.blocked;
            residual += row.residual;
        }
        out.append("TOTAL,").append(count).append(',').append(blocked).append(',').append(residual).append('\n');
        return out.toString();
    }

    private static String csv(String value) {
        if (value.contains(",") || value.contains("\"") || value.contains("\n")) {
            return "\"" + value.replace("\"", "\"\"") + "\"";
        }
        return value;
    }

    static final class Row {
        int count;
        int blocked;
        int residual;
    }
}
