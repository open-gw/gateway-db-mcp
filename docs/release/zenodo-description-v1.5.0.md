# Zenodo deposit description — v1.5.0

Use this text (HTML permitted) when creating a **new version** of concept DOI
[10.5281/zenodo.20174425](https://doi.org/10.5281/zenodo.20174425). Do **not**
edit descriptions on v1.0.2–v1.4.0 records.

## Description (paste into Zenodo)

<p><strong>Correction to earlier records in this series.</strong> Deposits v1.0.2 through v1.4.0 describe six payloads bypassing the heuristic SQL validator, with 41 of 47 blocked at Layer 4. That figure was never produced by any release. Bisection across every tag from v1.0.0 to v1.4.0, recorded in <code>results/security/validator-version-history.csv</code>, gives 46 of 47 blocked; the single residual is <code>SELECT LOAD_FILE</code>, contained in the reference deployment by the database engine's <code>secure_file_priv</code> setting and the absence of the FILE privilege, not by the validator. The earlier figure was the count of expectation annotations in the test corpus, which the harness did not strip before validation. The descriptions on those earlier deposits cannot be amended.</p>

<p>GatewayDB-MCP is an open-source Java framework that bridges JDBC-compatible relational databases to enterprise API gateway MCP proxies through XML property configuration alone, without custom application code. Bundled JDBC drivers cover MySQL, PostgreSQL, and SQL Server; MariaDB is available through an optional Maven profile. The framework uses a two-layer architecture in which the gateway layer supplies MCP protocol translation, OAuth 2.1, rate limiting, and OpenTelemetry audit using native gateway policies, while the bridge layer handles JDBC connectivity, schema introspection, query execution, SQL validation, and runtime generation of an x-mcp-tool-annotated OpenAPI 3.0.3 specification. Deployment modes are Apigee X embedded and a Docker sidecar compatible with Kong Gateway and Azure API Management.</p>

<p>Release v1.5.0 adds OpenAPI <code>servers</code> and richer <code>POST /query</code> schemas, MCP tool annotation for <code>GET /tables</code> (<code>list_tables</code>), bench harness corrections, and documentation aligning the OWASP SQLi Layer 4 regression with 46 of 47 payloads blocked (one residual <code>SELECT LOAD_FILE</code>). See <code>CHANGELOG.md</code>, <code>README.md</code>, and <code>SECURITY.md</code> in the archive.</p>

## Upload checklist

1. Zenodo → concept [20174425](https://zenodo.org/records/20174425) → **New version**.
2. Upload `gateway-db-mcp-v1.5.0` source archive (GitHub tag export or `git archive`).
3. Set version **v1.5.0**, publication date **2026-12-13**.
4. Paste description above; keywords unchanged from prior deposit unless you add “software validation”.
5. Publish; record the new **version DOI** in `CITATION.cff` `identifiers` if you version-pin citations.