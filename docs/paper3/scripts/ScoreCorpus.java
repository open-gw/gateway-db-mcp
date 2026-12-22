/*
 * ORIGINAL FILE — ScoreCorpus.java from the 2026-12-21 W8 bisection run.
 *
 * This is the scorer named in docs/paper3/faults/W8-bisection.log
 * ("Scorer source: ScoreCorpus.java (this run); not committed to production
 * tree"). It was recovered from leftover run artifacts of that session:
 *   /tmp/w8-bisection-out-rerun/ScoreCorpus.java
 * SHA-256 fac68407a27cd178d13709117a4de3dcf890b9a4c591432b02893a3ecdce2560
 * That leftover log is byte-identical to the committed W8-bisection.log.
 *
 * The scoring body below is the original source, unaltered. This block
 * comment is the only addition, stating that the file is the original.
 *
 * Method (as executed by this file): skip empty and comment lines; strip
 * [BYPASS-L4] and any trailing annotation from each payload line; call
 * QueryValidator.validate(payload, true) via reflection; count a
 * SecurityException or IllegalArgumentException as blocked.
 */

import java.nio.file.*;
import java.lang.reflect.*;

public class ScoreCorpus {
  static final String MARKER = "[BYPASS-L4]";
  public static void main(String[] args) throws Exception {
    Path corpus = Path.of(args[0]);
    Class<?> qv = Class.forName("io.github.opengw.dbmcp.security.QueryValidator");
    Method validate = qv.getMethod("validate", String.class, boolean.class);
    int total=0, blocked=0, residual=0, annotations=0;
    for (String raw : Files.readAllLines(corpus)) {
      String line = raw.trim();
      if (line.isEmpty() || line.startsWith("#")) continue;
      total++;
      int m = line.indexOf(MARKER);
      String payload;
      if (m < 0) {
        payload = line;
      } else {
        payload = line.substring(0, m).trim();
        annotations++;
      }
      try {
        validate.invoke(null, payload, true);
        residual++;
      } catch (InvocationTargetException ite) {
        Throwable c = ite.getCause();
        if (c instanceof SecurityException || c instanceof IllegalArgumentException) {
          blocked++;
        } else if (c instanceof Exception) {
          throw (Exception) c;
        } else if (c instanceof Error) {
          throw (Error) c;
        } else {
          throw new RuntimeException(c);
        }
      }
    }
    System.out.printf("total=%d blocked=%d residual=%d annotations_on_payload_lines=%d%n",
      total, blocked, residual, annotations);
  }
}
