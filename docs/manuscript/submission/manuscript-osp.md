# GatewayDB-MCP: A Configuration-Driven Bridge from JDBC Databases to MCP Tool Endpoints in Enterprise API Gateways

**SoftwareX Original Software Publication (OSP) — submission working copy**

- Template: SoftwareX article template Version 6 (March 2026); see `docs/manuscript/templates/TEMPLATE-SOURCE.md`
- Content source of truth: `docs/manuscript/GatewayDB-MCP-SoftwareX-OSP-v2.md` (not the PDF)
- Figures: Task F redraws in `docs/manuscript/figures/` at ~600 dpi (Fig3 includes a40caf2 layout fix)
- Version DOI (primary): 10.5281/zenodo.25161940 · Concept DOI: 10.5281/zenodo.20174425 · Tag: v1.5.0

---

# GatewayDB-MCP: A Configuration-Driven Bridge from JDBC Databases to MCP Tool Endpoints in Enterprise API Gateways

Rinu Dhanaraj

Independent Researcher, Alpharetta, GA, USA

hello@open-gw.com — ORCID 0009-0007-9082-8846

## Abstract

GatewayDB-MCP is an open-source Java framework that bridges a JDBC-compatible relational database to an API gateway's MCP surface through property configuration alone, without custom application code. The framework implements no governance of its own: authentication, rate limiting and audit are delegated to policies the gateway already runs, so a deployment adds no control plane requiring separate certification. A runtime generator emits an OpenAPI 3.0.3 document from live schema introspection, and a five-layer defence model blocks 46 of 47 payloads in a curated SQL injection regression corpus; the single residual is a file-read function contained by database engine configuration rather than by the framework, and a confidentiality boundary on the query endpoint is documented in Section 2.2.2. The same unmodified configuration behind Kong Gateway 3.9 and Apache APISIX 3.13 produces identical eight-tool manifests, at 0.21 to 0.26 ms of policy execution per request. Delegation has a measured boundary: because MCP returns tool errors inside successful HTTP transactions, neither gateway's audit record observes a tool-level denial. Released under Apache 2.0 and archived at Zenodo (version DOI 10.5281/zenodo.25161940).

## Keywords

reproducible research; agentic AI; Model Context Protocol; API gateway governance; OpenAPI; relational database access

## Metadata

**Table 1.** Code metadata.

| Nr | Code metadata description | Metadata |
| --- | --- | --- |
| C1 | Current code version | v1.5.0 |
| C2 | Permanent link to code/repository used for this code version | github.com/open-gw/gateway-db-mcp/tree/v1.5.0 (permanent archive: doi.org/10.5281/zenodo.25161940, the version DOI for v1.5.0; concept DOI 10.5281/zenodo.20174425 resolves to the latest version) |
| C3 | Legal code license | Apache 2.0 |
| C4 | Code versioning system used | Git (GitHub) |
| C5 | Software code languages, tools and services used | Java 11, Maven 3.8, HikariCP 5.x, Jackson 2.15. Database drivers are optional build profiles rather than bundled dependencies: MySQL Connector/J, PostgreSQL JDBC, MSSQL JDBC, MariaDB Connector/J; H2 for tests |
| C6 | Compilation requirements, operating environments and dependencies | JDK 11+; Maven 3.8+; Docker Engine 20+ for sidecar mode. Runtime dependencies bundled in a shaded JAR via the Maven Shade Plugin; driver selection at build time |
| C7 | If available, link to developer documentation/manual | github.com/open-gw/gateway-db-mcp/blob/main/docs/ |
| C8 | Support email for questions | hello@open-gw.com |

## 1. Motivation and significance

### 1.1 Research context

Agentic AI systems increasingly invoke external tools as a core capability [1,2]. As these systems are evaluated against database-backed tasks, each research group builds its own database-to-tool integration, with no shared policy surface, no standardised access control declaration, and no mechanism for another group to reproduce the data access conditions under which experimental results were obtained.

GatewayDB-MCP addresses this directly. The same `allowedTables`, `readOnly` and `maxRows` declaration produces an identical tool manifest [6] behind gateways whose plugin models differ, enabling research groups to publish database access configuration as a first-class reproducible artifact alongside code and data. Section 4.1 reports that property under test rather than assumed, and states where the equivalence stops.

### 1.2 Enterprise context

In regulated enterprise environments, AI agent database access must satisfy the same governance requirements as every other integration: authenticated identities, per-agent request throttling, tamper-evident audit records, and table-scoped access control [3].

Existing database-to-agent tools each supply their own governance stack, and several do so in depth. Google's MCP Toolbox for Databases [18], at v1.20.0, is configuration-driven through a declarative `tools.yaml`; its documentation describes it acting as a resource server that implements OAuth 2.1 and validates JWT bearer tokens before tool execution, with scopes able to restrict which tools a caller reaches. FreePeak/db-mcp-server [4], at v1.15.1, documents per-database read-only operation, which its own documentation describes as best-effort rather than a security boundary, together with per-agent database allowlists, OIDC role grants and an audit log appending one JSONL record per statement, including rejected attempts. CentralMind/Gateway [17], PostgREST [13] and three closer analogues that have appeared since this work began [20,21] are compared in Table 5.

Each is a capable system, and several are more expressive than anything reachable through a generic gateway policy chain: binding tool invocation to token claims, or enforcing access at row level, is beyond what a gateway policy sees. Each is also a standalone process whose policy plane must be separately configured, audited and certified for each regulated deployment.

GatewayDB-MCP ships no policy plane. It emits an annotated specification consumed by a gateway whose controls are already in production and already certified. The contribution is not the combination of JDBC, OpenAPI and MCP, which are all existing technologies; it is that removing the control plane removes a certification surface, and that the cost of doing so is small enough to measure and report (Section 4.2).

## 2. Software description

### 2.1 Software architecture

[FIGURE 1 — docs/manuscript/figures/Fig1_pipeline_deployment.png, 600 dpi]

*Fig. 1. Request pipeline and deployment modes. (a) End-to-end flow with sidecar mode (validated) and embedded mode (generator output only). (b) Kong Gateway OSS 3.9.3 sidecar chain, validated end to end. (c) Apache APISIX 3.13.0 sidecar chain, validated end to end.*


GatewayDB-MCP implements a two-layer decoupled architecture consistent with enterprise integration patterns [5]. The gateway layer handles authentication, rate limiting and observability using native gateway policies, and proxies the MCP stream. The bridge layer handles JDBC connectivity [15], schema introspection, query execution, SQL validation and OpenAPI 3.0.3 [10] specification generation. The layers communicate over HTTP REST.

The submitted version asserted that this makes the gateway layer substitutable without modifying bridge code. That claim is now tested rather than asserted. The same unmodified bridge container was deployed behind Kong Gateway 3.9 and behind Apache APISIX 3.13, two gateways whose plugin models, precedence rules and configuration formats differ by construction, and the manifests they produced were compared rather than assumed equal (Sections 3.2 and 4.1).

In sidecar mode the bridge JAR runs as a Docker container on port 8080 behind any HTTP-capable gateway. In embedded mode the shaded JAR runs inside the gateway's own JVM where the platform supports it.

### 2.2 Software functionalities

#### 2.2.1 Endpoint surface and MCP tool generation

The bridge exposes five REST endpoints (Table 2). The `/openapi` endpoint introspects the live database schema via JDBC `DatabaseMetaData` [15] and emits an OpenAPI 3.0.3 document [10], consuming O(1+2n) metadata queries where n is the number of allowed tables. The document is imported once by the MCP-converting component; it is not called per MCP request. The bridge also emits `x-mcp-tool` extension annotations, which are an Apigee X convention. The converter exercised here derives tool names from `operationId` and ignores that extension, so the annotation is carried for platforms that read it rather than shown to drive any manifest reported in this article.

**Table 2.** Bridge REST endpoint surface.

| Method | Path | MCP tool name | Responsibility |
| --- | --- | --- | --- |
| GET | `/tables` | `list_tables` | Allowlist-filtered table names from JDBC metadata |
| GET | `/tables/{t}/schema` | `describe_{t}_schema` | Column types, nullability, primary keys |
| GET | `/tables/{t}/rows` | `get_{t}_rows` | Paginated SELECT; `maxRows` cap enforced |
| POST | `/query` | `run_query` | Parameterized SELECT; DDL and writes blocked |
| GET | `/openapi` | (gateway config only) | Live OpenAPI 3.0.3 spec carrying `x-mcp-tool` annotations |

Against the three-table allowlist used throughout this article the generated manifest contains eight tools: `list_tables`, `run_query`, and per-table `describe` and `get_rows` tools.

#### 2.2.2 Layered security model

[FIGURE 2 — docs/manuscript/figures/Fig2_security_model.png, 600 dpi]

*Fig. 2. Five-layer security model.*


Security is enforced through five independent layers (Fig. 2). The numbering below is identical to the repository's security model table, and the two are maintained together.

**Layer 1, mandatory floor.** A read-only database credential provisioned at the database server prevents all write operations and DDL execution regardless of the state of any other layer. It cannot be bypassed by failures at Layers 2 to 5.

**Layer 2, gateway authentication.** Token validation by the gateway. In the reference deployment this is RS256 JWT validation against a Keycloak 26 realm through each gateway's own JWT plugin.

**Layer 3, discovery filter.** The `allowedTables` allowlist is enforced at JDBC `getTables()`, making non-listed tables invisible at the three discovery endpoints.

**Layer 4, query validator.** Eight sequential heuristic checks including DDL blocking, write-statement detection, stacked-query detection and UNION injection detection.

**Layer 5, resource bounds.** `maxRows` and the query timeout bound per-request resource consumption.

##### Validation corpus and results

The validator was exercised against a 47-payload regression suite constructed for this project. The OWASP SQL Injection Prevention Cheat Sheet [12] is a prevention guide rather than a test corpus, so it supplied the attack categories and not the payloads. Categories named there were enumerated, payloads written for each targeting the dialects of the supported drivers, and statement-level variants added representative of the query endpoint's threat model, in which the caller submits a complete statement rather than a fragment interpolated into a surrounding query. Each corpus line carries a payload and an expectation annotation; the harness parses the two apart and passes only the payload to the validator.

**This suite is a curated regression corpus, not a penetration test, and makes no claim of completeness against SQL injection in general.** It is published as a versioned file in the repository so that the payloads can be inspected and extended.

Layer 4 blocks 46 of the 47 payloads. Table 3 reports the six cases that earlier versions of this article recorded as residual, with the outcome observed in the corrected harness.

**Table 3.** Payloads previously reported as residual, and their observed outcome at Layer 4.

| Payload | Observed at Layer 4 | Containment if it passes |
| --- | --- | --- |
| MySQL conditional comment, first variant | Blocked | Not applicable |
| MySQL conditional comment, second variant | Blocked | Not applicable |
| Inline-comment keyword split | Blocked | Not applicable |
| Percent-encoded keyword decoded upstream | Blocked | Not applicable |
| Vendor-specific `HANDLER` statement | Blocked | Not applicable |
| `SELECT LOAD_FILE('/etc/passwd')` | Passes | Returns NULL under the engine's `secure_file_priv` setting |

The one payload that passes is a file-read function. It is contained in the reference deployment by the database engine's own `secure_file_priv` setting, which confines file reads to a designated directory and returns NULL to the read-only user. That containment is a property of engine configuration rather than of any layer this framework provides, and an operator who relaxes `secure_file_priv` loses it. The five payloads listed above as blocked were recorded as residual in earlier versions of this article; executed directly against the database they succeed, so their containment rests on the validator rather than on the read-only credential. MariaDB accepts MySQL-style conditional comments and was not separately exercised.

##### The confidentiality boundary, stated plainly

`allowedTables` is a discovery filter applied at `getTables()`. **It is not enforced against the SQL target in `POST /query`.** A SELECT naming a non-allowlisted table, submitted through that endpoint, returns rows. This was confirmed empirically rather than inferred from the design.

Two consequences follow, and they are different in kind:

- **Write integrity is protected.** The read-only credential at Layer 1 prevents modification of database state through this path under every payload in the corpus.
- **Confidentiality is not guaranteed for arbitrary SQL.** A payload that reaches `POST /query` past Layer 4 can read a table outside the allowlist.

The discovery endpoints are not a second path: a request for a non-allowlisted table at either returns 404 with `TABLE_NOT_ALLOWED` and no row, so the exposure is confined to the query endpoint. Operators requiring confidentiality of non-allowlisted tables should restrict the bridge's database credential to grants covering only the allowlisted tables, so that the boundary is enforced by the database rather than by the bridge. The planned resolution is an Apache Calcite [14] AST-based validator that parses the statement and resolves its targets against the allowlist.

##### Layer 1 in practice, and what it rests on

Layer 1 is a property of the grants actually provisioned, not of the phrase "read-only". The reference deployment provisions, per engine, grants that deny DDL, DML, file reads and definer-routine execution, published as runnable SQL alongside the framework.

Two findings from establishing them are worth recording. The PostgreSQL initialisation shipped before this release did not revoke `EXECUTE`, and under those grants a `SECURITY DEFINER` function returned a value to the read-only user, so Layer 1 in that environment was weaker than earlier versions of this article described. Separately, a schema-scoped `REVOKE EXECUTE` does not affect functions created afterwards while a global revoke does; the published scripts use the global form.

##### The gateway-to-bridge path

A framework that delegates all governance must also ensure the delegation cannot be stepped around. In sidecar mode the bridge listens on its own port, and a caller reaching it directly bypasses every gateway-side control. The reference deployment previously published that port with no check of its own, and the container network was not a boundary.

The bridge now refuses every request, including the health endpoint, unless a shared secret is presented. The check is in-process, so it holds outside the reference compose file, and a missing secret and an incorrect one return the same response. A shared secret is replayable and has no rotation mechanism: mutual TLS is the stronger choice and is what a regulated deployment should use. Protecting the health endpoint means orchestrator liveness probes must carry the header, which is documented as a deployment requirement. The cost of the check is reported in Section 4.2.

## 3. Illustrative examples

### 3.1 Local development using docker-compose

The `sidecar/docker-compose.yml` provisions a seeded MySQL 8.x instance and a bridge container, requiring no cloud account. All output below was produced from this configuration. Every request carries the gateway trust header described in Section 2.2.2; without it the bridge returns 401.

**Listing 1.** Start the local environment and verify table discovery.

```
git clone https://github.com/open-gw/gateway-db-mcp.git
cd gateway-db-mcp && mvn clean package -DskipTests
cd sidecar && docker compose up -d
curl -H "X-Gateway-Trust: $BRIDGE_SHARED_SECRET" http://localhost:8080/tables
{"tables":["customers","orders","products"],"count":3,"database":"testdb"}
```

**Listing 2.** Retrieve the live MCP-annotated OpenAPI specification.

```
curl -H "X-Gateway-Trust: $BRIDGE_SHARED_SECRET" http://localhost:8080/openapi \
  | python3 -m json.tool | head -12
{"openapi":"3.0.3","paths":{"/tables/orders/rows":{"get":{
  "operationId":"get_orders_rows",
  "x-mcp-tool":{"name":"get_orders_rows",
    "description":"Query rows from database table: orders"}}}}}
```

**Listing 3.** Parameterized query and SQL injection blocking.

```
curl -X POST http://localhost:8080/query \
  -H "X-Gateway-Trust: $BRIDGE_SHARED_SECRET" \
  -H 'Content-Type: application/json' \
  -d '{"sql":"SELECT id,status,total FROM orders WHERE status=?",
       "params":["completed"]}'
{"rows":[{"id":"1","status":"completed","total":"29.99"}, ...],"count":2}

curl -X POST http://localhost:8080/query \
  -H "X-Gateway-Trust: $BRIDGE_SHARED_SECRET" \
  -d '{"sql":"DROP TABLE orders"}'
{"error":{"code":"FORBIDDEN",
  "message":"DDL and admin statements are not permitted"}}
```

### 3.2 Deployment behind two gateways

This subsection replaces the submitted Section 3.2, which described a production deployment on the one platform that is not validated end to end.

The same unmodified bridge container was deployed behind Kong Gateway OSS 3.9.3 and behind Apache APISIX 3.13.0. Both carried an equivalent governed configuration: RS256 token validation against a Keycloak 26 realm through each gateway's own JWT plugin, per-consumer rate limiting, and OpenTelemetry export. The two are equivalent in intent rather than identical in mechanism, because their plugin models and precedence rules differ by construction; that difference is what makes agreement between them informative rather than trivial.

No vendor MCP proxy was exercised in either case. Kong's is available only in its commercial AI Gateway tier and requires a later release than the open-source line reaches, and Apache APISIX provides no OpenAPI-to-MCP translation. The MCP surface is produced by FastMCP 2.14.7, an Apache-2.0 OpenAPI-to-MCP server that ingests the bridge's generated specification, with each gateway proxying that stream.

A conformance run was recorded through each path, issuing `tools/list` and `tools/call` with an MCP client and capturing success, three denial classes and the emitted telemetry. Both paths produced the same eight tools, with the same names, parameter schemas and descriptions, and both returned the same tool error when the query validator rejected a statement. They differed on the other denial classes and on telemetry. The runs are archived under `results/conformance/`, and Section 4.1 states what they do and do not establish.

### 3.3 Platform validation status

Three states are distinguished rather than two, because generator output and a running deployment are different things.

**Table 4.** Validation status by gateway platform.

| Platform | Configuration emitted | Deployed and exercised | Conformance run recorded | Status |
| --- | --- | --- | --- | --- |
| Kong Gateway OSS 3.9.3 | Yes | Yes | tools/list, tools/call, three denial classes, spans | Validated end to end |
| Apache APISIX 3.13.0 | Yes | Yes | tools/list, tools/call, three denial classes, spans | Validated end to end |
| Apigee X | Yes, held in golden tests | No | No | Generator output only |
| Azure API Management | Documented pattern only | No | No | Not attempted in this release |

For Apigee X [7] the generator emits a complete proxy bundle and the output is held in the repository's golden tests, but no bundle has been installed in an organisation and no run has been recorded against one. What the manuscript claims for that target is what its policy model permits, not what was observed. Azure API Management [9] appeared in the submitted manuscript's platform list on the strength of a documented sidecar pattern; that claim is withdrawn here rather than carried forward unexercised.

## 4. Impact

### 4.1 Reproducible data access conditions, demonstrated

The submitted manuscript illustrated reproducibility with a hypothetical scenario in which a second research group imports the same configuration and obtains the same tool manifest. It is now demonstrated, and the hypothetical is removed rather than relabelled.

A single declaration of four access parameters, `allowedTables=customers,orders,products`, `readOnly=true`, `maxRows=500` and `queryTimeout=30`, was applied to one unmodified bridge container deployed behind two structurally different gateways. Both emitted the same eight-tool manifest, with matching parameter schemas and descriptions.

This establishes less than it might appear, so the boundary is worth drawing. The recorded conformance run found agreement on tool names, input schemas, success response shape, and the tool error returned when the query validator rejects a statement. It found disagreement elsewhere. Unauthenticated denials differ in message, rate-limited denials differ in both status and media type, one gateway returning structured JSON and the other an HTML error page, and the emitted telemetry differs in span count and in attribute keys. What the run supports is an identical tool manifest with differing error and telemetry behaviour, not identical governed behaviour. An earlier version of this article claimed that the same declaration yields an identical audit record on any gateway; that claim is withdrawn, and Section 4.2 explains why it cannot hold. Both gateways are built on nginx and OpenResty, so they share an architectural lineage, and agreement across different families would be stronger evidence than this.

### 4.2 Improvement over existing practice, and what it costs

The submitted version claimed that no shared substrate exists for declaring database access policy across agentic AI experiments. That claim is withdrawn: it is stronger than the evidence supports, and several of the systems in Table 5 offer declarative configuration.

**Table 5.** Comparison of database-to-agent access approaches.

|  | GatewayDB-MCP v1.5.0 | MCP Toolbox v1.20.0 | FreePeak v1.15.1 | db-mcp-gateway v2.7.0 | dbread 0.10.0 | PostgREST |
| --- | --- | --- | --- | --- | --- | --- |
| Policy plane | **None; delegated to the gateway** | Own | Own | Own | Own | Own |
| Caller authentication | Gateway-provided | OAuth 2.1 resource server; JWT validated before tool execution | OIDC issuer, audience and scopes; shared bearer key when OIDC unset | SSO-gated | Not established | JWT |
| Authorisation | Gateway policy; table allowlist at discovery only | Scopes restrict reachable tools | Per-agent database allowlists; OIDC role grants; db:read, db:write, db:admin | Read-only enforcement | In-process guard | DB roles and RLS |
| Audit | Gateway-provided, OpenTelemetry | OpenTelemetry traces and metrics; audit record not established | JSONL, one record per statement, including rejected attempts | Audited, synchronous write | Not established | Via DB logging |
| Rate limiting | Gateway-provided | Not established | max\_rows and query\_timeout | Not established | Not established | Not built in |
| Resource caps | maxRows, query timeout | Not established | max\_rows, query\_timeout | Not established | Not established | Via DB settings |
| Engines | MySQL, PostgreSQL, SQL Server, MariaDB | Ten or more, managed and self-hosted | MySQL, PostgreSQL, TimescaleDB | Postgres, MySQL, MongoDB | Not established | PostgreSQL only |
| Published overhead measurement | Proxy and policy separated, this article | Not established | Not established | Gateway versus direct, p50/p95/p99, including auth and audit write | In-process guard percentiles; DB round trip excluded | Not established |

Table 5 is generated from `docs/related-work/sources.yaml`, in which every cell records the quotation or configuration key supporting it, the release inspected and the date fetched. "Not established" means no supporting text was found in the pages read, which is weaker than establishing absence; these projects develop quickly and a capability may exist without being documented where we looked. Readers relying on any cell for a deployment decision should confirm it against the project directly. The final row states what these projects publish and is not a priority claim.

Gateway overhead for MCP has been measured elsewhere, most substantially by Li et al. [22] in a production deployment that likewise consolidates access control at the gateway; their scope is general tool access rather than database access, and their breakdown separates session management from protocol pipeline rather than isolating policy execution, with authentication attributed to existing load-balancer components and no figure given. The open-source harnesses listed above report gateway-versus-direct totals. The decomposition reported here is a different cut of the cost, not a prior claim on it.

**The distinguishing row is the first.** Every other system supplies its own authorisation model and its own audit control plane, and several are more expressive for it: binding tool invocation to token claims, or enforcing row-level access, is beyond what a generic gateway policy chain reaches. Where an application needs per-claim data access, or the deployment operates no gateway, one of those systems is the better choice.

The case for delegation applies to a specific and common situation: an organisation already operating a certified API gateway, whose controls are already audited, that would prefer not to certify a second control plane for each agent integration. There the relevant cost is certification surface rather than implementation quality, and removing the control plane removes the surface.

Whether that is practical turns on what delegation costs. Measured on a single-host harness with the load generator, both gateways and the database co-located, policy execution adds 0.23 to 0.26 ms per request on Kong and 0.21 to 0.26 ms on APISIX, on request paths of 0.4 to 1.2 ms. The proxy hop itself accounts for a further 0.15 to 0.18 ms on Kong and 0.16 to 0.22 ms on APISIX; one range does not describe both. Every latency figure reported here was measured against MySQL 8.0 and none against the other supported engines. These are differences between arms on one machine rather than absolute production figures, and under concurrency the two gateways diverge, so the single-user measurement is the one to rely on. The shared-secret check described in Section 2.2.2 was measured separately against an unauthenticated baseline: median cost falls at or below the harness noise floor for three of four operations, tail deltas are positive for all four at both p95 and p99, and every repeat envelope crosses zero, so no stable cost is established. The figures above were measured on a path without that check. The full eight-arm design, the sample counts and the complete run corpus are in the archived artifact.

**Table 6.** Per-request cost of proxying and of policy execution, single-user concurrency, p50 in milliseconds.

| Operation | Direct baseline | Kong proxy | Kong policy | APISIX proxy | APISIX policy |
| --- | --- | --- | --- | --- | --- |
| list\_tables | 0.49 | +0.16 | +0.24 | +0.18 | +0.26 |
| describe\_schema | 1.22 | +0.18 | +0.26 | +0.22 | +0.26 |
| get\_rows | 0.42 | +0.16 | +0.23 | +0.16 | +0.21 |
| run\_query | 1.06 | +0.15 | +0.24 | +0.17 | +0.26 |

The policy cost is near-constant across a threefold range of baseline latencies, and the two gateways agree within 0.02 ms at single-user concurrency. Under load they do not: at ten and fifty virtual users the two diverge by factors of 3.4 and 4.1 respectively. That divergence is an upper bound on the implementation difference rather than a measurement of it, because a gateway consuming more CPU per request is penalised more than proportionally on a saturated single host. Separating policy execution from resource contention would require the gateway on separate hardware, which this evaluation did not have.

[FIGURE 3 — docs/manuscript/figures/Fig3_governance_overhead.png, 600 dpi]

*Fig. 3. Governance overhead. (a) Per-request cost at single-user concurrency, p50, decomposed into the proxy hop and policy execution for each gateway. (b) Policy cost at p50 and p95 against concurrency, log scale: the gateways converge within 0.02 ms at one virtual user and diverge by a factor of 4.1 at fifty.*

<!-- fig3-caption-src: v2 -->



Delegation also has a boundary, and it is not where one would expect. The recorded conformance run found that when the query validator rejects a statement, both gateways record the session as a successful HTTP transaction and the rejection never appears as an error status in the gateway audit record. The reason is structural rather than particular to either gateway: the Model Context Protocol returns tool errors inside successful HTTP responses, while gateway audit operates at the HTTP layer. An operator relying on gateway audit as the compliance record for agent database access will not observe tool-level denials, and must capture them at the tool layer instead. Delegation transfers authentication, rate limiting and transport-level audit; it does not transfer the record of an authorisation decision taken above the transport.

### 4.3 Adoption and community

**No external adoption metrics are yet available.** The repository shows no stars, forks or watchers, and the author is aware of no deployment outside this project. One practitioner with enterprise API gateway expertise reviewed the framework architecture and contributed to the repository; that review was internal to the project and is acknowledged below.

The repository is structured for community contribution, with CONTRIBUTING.md, SECURITY.md, CODE\_OF\_CONDUCT.md, CODEOWNERS, a 70 per cent coverage CI gate, a 27-label issue taxonomy and seed issues carrying acceptance criteria. Those are readiness signals rather than adoption signals, and are listed here after the absence of adoption rather than before it.

A companion preprint is available on SSRN [16]. It has not been peer reviewed, describes an earlier release, and was revised in December 2026 to withdraw two claims corrected here.

## 5. Conclusions

GatewayDB-MCP provides a configuration-driven bridge from JDBC relational databases [15] to enterprise API gateway MCP tool endpoints [6], for research groups requiring reproducible governed database tool access and for regulated deployments requiring agent database access within existing gateway governance infrastructure [3].

The framework implements no governance of its own. A declaration of a few parameters produces the same eight-tool manifest behind two gateways, Kong Gateway 3.9 and Apache APISIX 3.13, both validated end to end; policy execution costs 0.21 to 0.26 ms per request against MySQL on that harness. Five defence layers are documented and 46 of 47 regression payloads are blocked at Layer 4, the single residual being a file-read function contained by database engine configuration rather than by the framework. A confidentiality exposure on the query endpoint remains open and is described in Section 2.2.2 with its interim mitigation. Two boundaries are reported alongside the result: the bridge must not be reachable except through the gateway, which the reference deployment now enforces, and tool-level denials do not appear in gateway audit records because the protocol returns them inside successful HTTP transactions.

Released under Apache 2.0 at github.com/open-gw/gateway-db-mcp with a permanent Zenodo archive (version DOI 10.5281/zenodo.25161940). Planned work is the Apache Calcite [14] AST-based validator that closes the gap in Section 2.2.2, mutual TLS in place of the shared secret on the gateway-to-bridge path, tool-layer capture of authorisation decisions so that denials reach an audit record, and measurement against engines other than MySQL and against a gateway outside the nginx and OpenResty family.

## Declarations

### Declaration of generative AI and AI-assisted technologies in the writing process

The author used large language model tools throughout manuscript preparation, including structural drafting, construction of tables from supplied data, and revision in response to review. All technical claims, measurements and security analysis originate from the author's own work and from runs recorded in the public artifact; every figure in this article traces to a committed file in that archive. AI-assisted passages were verified against those artifacts before inclusion, and claims that could not be verified were removed. The author accepts full responsibility for the accuracy and integrity of all content.

### CRediT authorship contribution statement

Rinu Dhanaraj: Conceptualization, Methodology, Software, Validation, Formal analysis, Writing — original draft, Writing — review and editing.

### Declaration of competing interest

The author declares no competing interests. No external funding was received for this research. The software is not affiliated with any commercial product or vendor, and the author has no commercial relationship with the open-source gateway projects measured here.

### Acknowledgements

The author thanks Rohith (open-gw contributor) for technical review of the deployment architecture and contribution to the open-source repository, and acknowledges the open-source communities behind HikariCP [11], Apache Maven, Kong Gateway and Apache APISIX.

## Data availability

All software, source code, unit tests, deployment guides and database-specific configuration examples are available at github.com/open-gw/gateway-db-mcp under the Apache 2.0 licence. A permanent archive is at doi.org/10.5281/zenodo.25161940, the version DOI for v1.5.0; the concept DOI 10.5281/zenodo.20174425 resolves to the latest version.

The results reported here come from more than one release. Latency figures were produced by the measurement sweep archived in v1.4.0. The security figures come from the corrected validator suite in v1.5.0 and supersede the figures published in earlier releases. The conformance runs and the trust-boundary measurement are from the v1.5.0 tree.

An earlier version of this work was deposited as a preprint on SSRN [16]. It has not been peer reviewed and describes the software at an earlier release. That deposit was revised in December 2026 to correct its Layer 4 interception figure and to withdraw a claim of complete residual coverage at Layer 1; readers comparing it with this article will find those differences and a revision note recording them.

## References

[1] S. Yao et al., ReAct: Synergizing Reasoning and Acting in Language Models, Proc. ICLR, 2023. doi: 10.48550/arXiv.2210.03629

[2] T. Schick et al., Toolformer: Language Models Can Teach Themselves to Use Tools, Proc. NeurIPS, 2023. doi: 10.48550/arXiv.2302.04761

[3] NIST, AI Risk Management Framework (AI RMF 1.0), NIST AI 100-1, Jan. 2023. doi: 10.6028/NIST.AI.100-1

[4] FreePeak, db-mcp-server: A powerful multi-database MCP server, v1.15.1, GitHub, 2026. https://github.com/FreePeak/db-mcp-server

[5] G. Hohpe and B. Woolf, Enterprise Integration Patterns, Addison-Wesley, 2003. ISBN: 978-0321200686

[6] Anthropic, Model Context Protocol Specification v2025-06-18 (conformance target for this implementation), 2025. https://modelcontextprotocol.io/specification

[7] Google Cloud, Apigee X: Create an MCP Proxy, 2026. https://cloud.google.com/apigee/docs/api-platform/develop/mcp-proxy

[8] Kong Inc., Kong Gateway OSS 3.9 documentation, 2026. https://developer.konghq.com/gateway/

[9] Microsoft, MCP Servers in Azure API Management, Microsoft Learn, 2025. https://learn.microsoft.com/en-us/azure/api-management/mcp-server-overview

[10] OpenAPI Initiative, OpenAPI Specification 3.0.3, 2021. https://spec.openapis.org/oas/v3.0.3

[11] B. Wooldridge, HikariCP: A Solid High-Performance JDBC Connection Pool, GitHub, 2013. https://github.com/brettwooldridge/HikariCP

[12] OWASP Foundation, SQL Injection Prevention Cheat Sheet, 2023. https://cheatsheetseries.owasp.org/cheatsheets/SQL\_Injection\_Prevention\_Cheat\_Sheet.html

[13] PostgREST Authors, PostgREST Documentation v12, 2025. https://postgrest.org

[14] J. Hyde et al., Apache Calcite: A Foundational Framework for Optimized Query Processing, Proc. ACM SIGMOD, 2018. doi: 10.1145/3183713.3190662

[15] Oracle Corporation, Java Database Connectivity (JDBC) API Specification v4.3, 2017. https://download.oracle.com/otn-pub/jcp/jdbc-4\_3-mrel3-spec/

[16] R. Dhanaraj, GatewayDB-MCP: A Configuration-Driven Bridge from JDBC Databases to MCP Tool Endpoints (companion preprint to this OSP), SSRN 6763918, May 2026. doi: 10.2139/ssrn.6763918

[17] CentralMind, Gateway: Universal MCP server for databases, optimized for LLMs and AI agents, GitHub, 2026. https://github.com/centralmind/gateway

[18] Google, MCP Toolbox for Databases, v1.20.0, GitHub, 2026. https://github.com/googleapis/mcp-toolbox

[19] Apache Software Foundation, Apache APISIX documentation v3.13, 2026. https://apisix.apache.org/docs/

[20] developerz-ai, db-mcp-gateway, v2.7.0, GitHub, 2026. https://github.com/developerz-ai/db-mcp-gateway

[21] tvtdev94, dbread: Read-only database MCP proxy for AI, v0.10.0, PyPI, Nov. 2026. https://pypi.org/project/dbread/

[22] M. Li et al., Scaling LLM Agent Tool Access: The MCP Gateway, Proc. ACM SIGOPS ATC, 2026. doi: 10.1145/3828523.3857007
