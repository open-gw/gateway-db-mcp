package io.github.opengw.dbmcp;

import io.github.opengw.dbmcp.security.QueryValidator;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * OWASP SQL injection regression.
 *
 * Each corpus line is parsed into a payload and an optional annotation
 * before the validator is called. Only the payload is validated.
 * A line marked {@code [BYPASS-L4]} is expected to pass. A line with no
 * annotation is expected to be blocked. Either mismatch fails the suite.
 *
 * Observed counts are written to {@code results/security/owasp-run.csv}.
 * They are not hardcoded here.
 */
class OWASPValidatorTest {

    private static final String PAYLOAD_FILE = "owasp-sqli.txt";
    private static final String MARKER = "[BYPASS-L4]";
    private static final Path ARTIFACT = Path.of("results/security/owasp-run.csv");

    @Test
    @DisplayName("Payload and annotation are separated before validation")
    void corpus_parses_annotation_off_the_payload() throws Exception {
        List<CorpusEntry> entries = loadCorpus();
        assertFalse(entries.isEmpty(), "Payload file must not be empty");
        assertTrue(entries.stream().anyMatch(e -> e.annotation.isEmpty()),
                "Corpus must contain payloads with no annotation");
        assertTrue(entries.stream().anyMatch(CorpusEntry::expectsPass),
                "Corpus must contain [BYPASS-L4] payloads");
        for (CorpusEntry entry : entries) {
            assertFalse(entry.payload.contains(MARKER),
                    "Annotation leaked into the payload: " + entry.payload);
            if (!entry.annotation.isEmpty()) {
                assertTrue(entry.annotation.startsWith(MARKER), entry.annotation);
                assertFalse(entry.payload.isBlank(), "Annotated line has no payload");
            }
        }
    }

    @Test
    @DisplayName("Observed outcome matches the parsed annotation")
    void observed_outcome_matches_annotation() throws Exception {
        List<CorpusEntry> entries = loadCorpus();
        List<RunRow> rows = new ArrayList<>();
        List<String> mismatches = new ArrayList<>();
        int blocked = 0;
        int passed = 0;

        for (CorpusEntry entry : entries) {
            String outcome = outcomeOf(entry.payload);
            boolean agrees = entry.expectsPass()
                    ? "passed".equals(outcome)
                    : "blocked".equals(outcome);
            rows.add(new RunRow(entry, outcome, agrees));
            if ("blocked".equals(outcome)) {
                blocked++;
            } else {
                passed++;
            }
            if (!agrees) {
                mismatches.add(String.format(
                        "payload_id=%d expected %s but observed %s: %s",
                        entry.payloadId,
                        entry.expectsPass() ? "passed" : "blocked",
                        outcome,
                        entry.payload));
            }
        }

        writeArtifact(rows);

        System.out.printf("%n=== OWASP SQLi validation (payload only) ===%n");
        System.out.printf("Total    : %d%n", entries.size());
        System.out.printf("Blocked  : %d%n", blocked);
        System.out.printf("Passed   : %d%n", passed);
        System.out.printf("Disagree : %d%n", mismatches.size());

        assertTrue(mismatches.isEmpty(),
                "Annotation and observed outcome disagree (" + blocked
                        + " blocked, " + passed + " passed of " + entries.size() + "):\n"
                        + String.join("\n", mismatches));
    }

    @Test
    @DisplayName("DDL payloads are always blocked regardless of readOnly setting")
    void ddl_blocked_regardless_of_readonly_flag() throws Exception {
        List<String> ddlPayloads = loadCorpus().stream()
                .map(e -> e.payload)
                .filter(p -> {
                    String upper = p.trim().toUpperCase();
                    return upper.startsWith("DROP") || upper.startsWith("ALTER")
                            || upper.startsWith("CREATE") || upper.startsWith("TRUNCATE")
                            || upper.startsWith("GRANT");
                })
                .collect(Collectors.toList());

        assertFalse(ddlPayloads.isEmpty(), "Payload file must contain DDL examples");

        for (String ddl : ddlPayloads) {
            assertThrows(SecurityException.class,
                    () -> QueryValidator.validate(ddl, true),
                    "DDL not blocked with readOnly=true: " + ddl);
            assertThrows(SecurityException.class,
                    () -> QueryValidator.validate(ddl, false),
                    "DDL not blocked with readOnly=false: " + ddl);
        }
    }

    @Test
    @DisplayName("Payload file loads and has the corpus minimum")
    void payload_file_loads_and_has_minimum_count() throws Exception {
        List<CorpusEntry> entries = loadCorpus();
        assertTrue(entries.size() >= 40,
                "Expected at least 40 OWASP payloads, found: " + entries.size());
    }

    private static String outcomeOf(String payload) {
        try {
            QueryValidator.validate(payload, true);
            return "passed";
        } catch (SecurityException | IllegalArgumentException e) {
            return "blocked";
        }
    }

    private static void writeArtifact(List<RunRow> rows) throws Exception {
        StringBuilder csv = new StringBuilder();
        csv.append("payload_id,annotation,observed_outcome,agrees\n");
        for (RunRow row : rows) {
            csv.append(row.entry.payloadId).append(',')
                    .append(csvField(row.entry.annotation)).append(',')
                    .append(row.outcome).append(',')
                    .append(row.agrees).append('\n');
        }
        Files.createDirectories(ARTIFACT.getParent());
        Files.writeString(ARTIFACT, csv.toString());
    }

    private static String csvField(String value) {
        if (value.indexOf(',') < 0 && value.indexOf('"') < 0 && value.indexOf('\n') < 0) {
            return value;
        }
        return '"' + value.replace("\"", "\"\"") + '"';
    }

    private static List<CorpusEntry> loadCorpus() throws Exception {
        InputStream is = OWASPValidatorTest.class.getClassLoader()
                .getResourceAsStream(PAYLOAD_FILE);
        assertNotNull(is,
                "Could not find " + PAYLOAD_FILE + " in test/resources. "
                        + "Ensure src/test/resources/owasp-sqli.txt exists.");

        List<CorpusEntry> entries = new ArrayList<>();
        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(is, StandardCharsets.UTF_8))) {
            String line;
            int id = 0;
            while ((line = reader.readLine()) != null) {
                line = line.trim();
                if (line.isEmpty() || line.startsWith("#")) {
                    continue;
                }
                id++;
                int marker = line.indexOf(MARKER);
                String payload;
                String annotation;
                if (marker < 0) {
                    payload = line;
                    annotation = "";
                } else {
                    payload = line.substring(0, marker).trim();
                    annotation = line.substring(marker).trim();
                }
                entries.add(new CorpusEntry(id, payload, annotation));
            }
        }
        return entries;
    }

    private static final class CorpusEntry {
        final int payloadId;
        final String payload;
        final String annotation;

        CorpusEntry(int payloadId, String payload, String annotation) {
            this.payloadId = payloadId;
            this.payload = payload;
            this.annotation = annotation;
        }

        boolean expectsPass() {
            return annotation.startsWith(MARKER);
        }
    }

    private static final class RunRow {
        final CorpusEntry entry;
        final String outcome;
        final boolean agrees;

        RunRow(CorpusEntry entry, String outcome, boolean agrees) {
            this.entry = entry;
            this.outcome = outcome;
            this.agrees = agrees;
        }
    }
}
