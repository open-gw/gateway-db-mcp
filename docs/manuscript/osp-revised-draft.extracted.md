# GatewayDB-MCP — SoftwareX OSP, revised draft (extracted)

> Source PDF: `GatewayDB-MCP-SoftwareX-OSP-revised-draft.pdf`
> Original title: `GatewayDB-MCP — SoftwareX OSP, revised draft.pdf`
> Extracted for W4/W5 editable working copy. PDF remains content source of truth for layout;
> named W4 edits are applied in this file (and in the W5 template conversion).

---

GatewayDB-MCP — SoftwareX OSP, revised 
draft
Dec 12, 2026  · Rinu
Revision of SOFTX-D-26-00994 for resubmission. Section numbering follows the 
submitted manuscript so the two can be diffed.
Front matter
GatewayDB-MCP: A Configuration-Driven Bridge from JDBC Databases to MCP Tool 
Endpoints in Enterprise API Gateways
Rinu Dhanaraj 
Independent Researcher, Alpharetta, GA, USA 
hello@open-gw.com • ORCID 0009-0007-9082-8846
Abstract
Research on agentic AI systems and regulated enterprise deployments both require 
governed, reproducible access to relational databases as tool endpoints. GatewayDB-
MCP is an open-source Java framework that bridges a JDBC-compatible relational 
database to an API gateway's MCP surface through property configuration alone, without 
custom application code. The framework implements no governance of its own: 
authentication, rate limiting and audit are delegated to policies the gateway already runs, 
so a deployment adds no control plane requiring separate certification. A runtime 
generator emits an OpenAPI 3.0.3 document from live schema introspection, and a five-
layer defence-in-depth model blocks 46 of 47 payloads in a curated SQL injection 
regression corpus; the single residual is a file-read function contained by database engine 
configuration rather than by the framework, and a documented confidentiality boundary 
on the query endpoint is described in §2.2.2. The same unmodified configuration 
deployed behind Kong Gateway 3.9 and Apache APISIX 3.13 produces identical eight-tool 
manifests, and delegation costs 0.21 to 0.26 ms of policy execution per request on that 
harness. Delegation has a measured boundary: because MCP returns tool errors inside 
successful HTTP transactions, neither gateway's audit record observes a tool-level denial. 
Released under Apache 2.0 and archived at Zenodo (concept DOI 
10.5281/zenodo.20174425).
1 / 20

Keywords
reproducible research; agentic AI; Model Context Protocol; API gateway governance; 
OpenAPI; relational database access
Metadata
Table 1. Code metadata (mandatory)
Nr Code metadata description Metadata
C1 Current code version v1.5.0
C2 Permanent link to code/repository 
used for this code version
github.com/open-gw/gateway-db-
mcp/tree/v1.5.0 (permanent archive: 
doi.org/10.5281/zenodo.25161940, the 
version DOI for v1.5.0; concept DOI 
10.5281/zenodo.20174425 resolves to the 
latest version)
C3 Legal code license Apache 2.0
C4 Code versioning system used Git (GitHub)
C5 Software code languages, tools and 
services used
Java 11, Maven 3.8, HikariCP 5.x, Jackson 
2.15. Database drivers are optional build 
profiles rather than bundled 
dependencies: MySQL Connector/J, 
PostgreSQL JDBC, MSSQL JDBC, MariaDB 
Connector/J; H2 for tests
C6 Compilation requirements, operating 
environments and dependencies
JDK 11+; Maven 3.8+; Docker Engine 20+ 
for sidecar mode. Runtime dependencies 
bundled in a shaded JAR via the Maven 
Shade Plugin; driver selection at build time
C7 If available, link to developer 
documentation/manual
github.com/open-gw/gateway-db-
mcp/blob/main/docs/
2 / 20

Nr Code metadata description Metadata
C8 Support email for questions hello@open-gw.com
Two changes to watch. C2 now carries the concept DOI, not the v1.0.0 version DOI, 
which resolves Reviewer 1's point 3 permanently rather than for one release. C5 
states that drivers are optional profiles, which is what lets the abstract stop implying 
that every JDBC database is equally validated (Reviewer 2, minor comments).
1. Motivation and significance
1.1 Research context
Agentic AI systems increasingly invoke external tools as a core capability [1,2]. As these 
systems are evaluated against database-backed tasks, each research group builds its own 
database-to-tool integration, with no shared policy surface, no standardised access 
control declaration, and no mechanism for another group to reproduce the data access 
conditions under which experimental results were obtained.
GatewayDB-MCP addresses this directly. The same allowedTables, readOnly and 
maxRows declaration produces an identical tool manifest [6] behind gateways 
whose plugin models differ, enabling research groups to publish database 
access configuration as a first-class reproducible artifact alongside code 
and data. 4.1 reports that property under test rather than assumed, and 
states where the equivalence stops.
1.2 Enterprise context
In regulated enterprise environments, AI agent database access must satisfy the same 
governance requirements as every other integration: authenticated identities, per-agent 
request throttling, tamper-evident audit records, and table-scoped access control [3].
Existing database-to-agent tools each supply their own governance stack, and several do 
so in depth. Google's MCP Toolbox for Databases [18], at v1.20.0, is configuration-driven 
through a declarative tools.yaml ; its documentation describes it acting as a resource 
server that implements OAuth 2.1 and validates JWT bearer tokens before tool execution, 
with scopes able to restrict which tools a caller reaches, alongside OpenTelemetry traces 
and metrics. CentralMind/Gateway [17] generates both MCP and OpenAPI surfaces from 
a live schema and adds authentication, OpenTelemetry audit, PII redaction and row-level 
3 / 20

policy. FreePeak/db-mcp-server [4], at v1.15.1, documents per-database read-only 
operation, which its own documentation describes as best-effort rather than a security 
boundary, together with per-agent database allowlists, OIDC role grants and the scopes 
db:read, db:write and db:admin; an audit log setting appends one JSONL record per 
statement, including rejected read-only attempts. PostgREST [13] is PostgreSQL-
exclusive, delegates authorisation to database roles and row-level security, and emits no 
MCP annotations. Closer analogues have appeared since this work began: developerz-
ai/db-mcp-gateway publishes a gateway-versus-direct measurement harness reporting 
p50, p95 and p99 including authentication, authorisation and a synchronous audit write; 
dbread publishes in-process guard percentiles while stating that the database round trip 
is not measured; and two unrelated projects share the name safedb-mcp.
Each is a capable system and several are more expressive than anything reachable 
through a generic gateway policy chain: binding tool invocation to token claims, or 
enforcing access at row level, is beyond what a gateway policy sees. Each is also a 
standalone process whose policy plane must be separately configured, audited and 
certified for each regulated deployment.
GatewayDB-MCP ships no policy plane. It emits an annotated specification consumed by 
a gateway whose controls are already in production and already certified. The 
contribution is not the combination of JDBC, OpenAPI and MCP, which are all existing 
technologies; it is that removing the control plane removes a certification surface, and 
that the cost of doing so is small enough to measure and report (§4.2).
2. Software description
2.1 Software architecture
GatewayDB-MCP implements a two-layer decoupled architecture consistent with 
enterprise integration patterns [5]. The gateway layer handles MCP protocol translation 
[6], authentication, rate limiting and observability using native gateway policies. The 
4 / 20

bridge layer handles JDBC connectivity [15], schema introspection, query execution, SQL 
validation and OpenAPI 3.0.3 [10] specification generation. The layers communicate over 
HTTP REST.
The submitted version asserted that this makes the gateway layer substitutable without 
modifying bridge code. That claim is now tested rather than asserted. The same 
unmodified bridge container was deployed behind Kong Gateway 3.9 and behind Apache 
APISIX 3.13, two gateways whose plugin models, precedence rules and configuration 
formats differ by construction, and the manifests they produced were compared rather 
than assumed equal (§3.2, §4.1).
In sidecar mode the bridge JAR runs as a Docker container on port 8080 behind any HTTP-
capable gateway. In embedded mode the shaded JAR runs inside the gateway's own JVM 
where the platform supports it.
2.2 Software functionalities
2.2.1 Endpoint surface and MCP tool generation
The bridge exposes five REST endpoints (Table 2). The /openapi  endpoint introspects 
the live database schema via JDBC DatabaseMetaData  [15] and emits an OpenAPI 
3.0.3 document [10], consuming O(1+2n) metadata queries where n is the number 
of allowed tables. The document is imported once by the MCP-converting 
component; it is not called per MCP request. The bridge also emits x-mcp-tool 
extension annotations, which are an Apigee X convention: the converter 
exercised here derives tool names from operationId and ignores that 
extension, so the annotation is carried for platforms that read it rather 
than shown to drive any manifest reported in this article.
Table 2. Bridge REST endpoint surface
Method Path MCP tool name Responsibility
GET /tables list_tables Allowlist-filtered table names 
from JDBC metadata
GET /tables/{t}/schema describe_{t}_schema Column types, nullability, 
primary keys
GET /tables/{t}/rows get_{t}_rows Paginated SELECT; maxRows  
cap enforced
5 / 20

Method Path MCP tool name Responsibility
POST /query run_query Parameterized SELECT; DDL 
and writes blocked
GET /openapi (gateway config only) Live x-mcp-tool -annotated 
OpenAPI 3.0.3 spec
Against the three-table allowlist used throughout this article the generated manifest 
contains eight tools: list_tables , run_query , and per-table describe  and get_rows  
tools.
2.2.2 Layered security model
Security is enforced through five independent layers. The numbering below is identical to 
the repository's security model table, and the two are maintained together.
Layer 1, mandatory floor. A read-only database credential provisioned at the database 
server prevents all write operations and DDL execution regardless of the state of any 
other layer. It cannot be bypassed by failures at Layers 2 to 5.
Layer 2, gateway authentication. OAuth 2.1 token validation by the gateway.
Layer 3, discovery filter. The allowedTables  allowlist is enforced at JDBC getTables() , 
making non-listed tables invisible at the three discovery endpoints.
Layer 4, query validator. Eight sequential heuristic checks including DDL blocking, write-
statement detection, stacked-query detection and UNION injection detection.
Layer 5, resource bounds. maxRows  and the query timeout bound per-request resource 
consumption.
Validation corpus and results
The validator was exercised against a 47-payload regression suite constructed for this 
project. The OWASP SQL Injection Prevention Cheat Sheet [12] is a prevention guide 
rather than a test corpus, so it supplied the attack categories and not the payloads. 
Categories named there were enumerated, payloads written for each targeting the 
dialects of the supported drivers, and statement-level variants added representative of 
the query endpoint's threat model, in which the caller submits a complete statement 
rather than a fragment interpolated into a surrounding query. Each corpus line carries a 
payload and an expectation annotation; the harness parses the two apart and passes only 
the payload to the validator.
6 / 20

This suite is a curated regression corpus, not a penetration test, and makes no claim of 
completeness against SQL injection in general. It is published as a versioned file in the 
repository so that the payloads can be inspected and extended.
Table 3. Payload outcomes at Layer 4, and the property at risk for each residual case
Payload category Cases Blocked at 
L4
Residual Integrity 
affected
Confidentiality 
affected
DDL and schema modification 9 9 0 No No
Write statements (INSERT, 
UPDATE, DELETE)
8 8 0 No No
Stacked queries 6 6 0 No No
UNION-based extraction 7 7 0 No No
Classic fragment-style injection 6 6 0 No No
Boolean and time-based blind 5 5 0 No No
MySQL conditional comment 
variants
2 0 2 No, L1 holds Yes
Inline-comment keyword split 1 0 1 No, L1 holds Yes
Percent-encoded keyword 
decoded upstream
1 0 1 No, L1 holds Yes
Vendor-specific HANDLER 
statement
1 0 1 No, L1 holds Yes
MySQL file-read function 1 0 1 No, L1 holds Yes
Total 47 41 (87%) 6
Table 3 must be regenerated from results/security/owasp-run.csv (PR #42), 
with category labels taken from the corpus file's own. The earlier 41 of 
47 figure was never produced by any run: bisection across every release 
from v1.0.0 to v1.4.0 found no version yielding it, and 47 minus the six 
expectation annotations is 41, which is where it came from. Every number 
in this table now traces to a committed artifact.
Layer 4 blocks 46 of the 47 payloads. The one that passes is a file-read function, SELECT 
LOAD_FILE. It is contained in the reference deployment by the database engine's own 
secure_file_priv setting, which confines file reads to a designated directory and returns 
NULL to the read-only user. That containment is a property of engine configuration rather 
than of any layer this framework provides, and an operator who relaxes secure_file_priv 
7 / 20

loses it. Five payloads that earlier versions of this article recorded as residual, being two 
MySQL conditional comment variants, an inline-comment keyword split, a percent-
encoded keyword and a vendor-specific HANDLER statement, are blocked at Layer 4. 
Executed directly against the database they succeed, so their containment rests on the 
validator rather than on the read-only credential; MariaDB accepts MySQL-style 
conditional comments and was not separately exercised.
The confidentiality boundary, stated plainly
allowedTables  is a discovery filter applied at getTables() . It is not enforced against 
the SQL target in POST /query . A SELECT naming a non-allowlisted table, submitted 
through that endpoint, returns rows. This was confirmed empirically rather than inferred 
from the design.
Two consequences follow, and they are different in kind:
Write integrity is protected. The read-only credential at Layer 1 prevents 
modification of database state through this path under every payload in the corpus.
Confidentiality is not guaranteed for arbitrary SQL. A payload that reaches POST 
/query  past Layer 4 can read a table outside the allowlist.
The discovery endpoints are not a second path: a request for a non-allowlisted table at 
either returns 404 with TABLE_NOT_ALLOWED and no row, so the exposure is confined 
to the query endpoint. Operators requiring confidentiality of non-allowlisted tables 
should restrict the bridge's database credential to grants covering only the allowlisted 
tables, so that the boundary is enforced by the database rather than by the bridge. The 
planned resolution is an Apache Calcite [14] AST-based validator that parses the 
statement and resolves its targets against the allowlist.
Layer 1 in practice, and what it rests on
Layer 1 is a property of the grants actually provisioned, not of the phrase "read-only". The 
reference deployment provisions, per engine, grants that deny DDL, DML, file reads and 
definer-routine execution, published as runnable SQL alongside the framework.
Two findings from establishing them are worth recording. The PostgreSQL initialisation 
shipped before this release did not revoke EXECUTE , and under those grants a SECURITY 
DEFINER  function returned a value to the read-only user, so Layer 1 in that environment 
was weaker than earlier versions of this article described. Separately, a schema-scoped 
REVOKE EXECUTE  does not affect functions created afterwards while a global revoke 
does; the published scripts use the global form.
8 / 20

The gateway-to-bridge path
A framework that delegates all governance must also ensure the delegation cannot be 
stepped around. In sidecar mode the bridge listens on its own port, and a caller reaching it 
directly bypasses every gateway-side control. The reference deployment previously 
published that port with no check of its own, and the container network was not a 
boundary.
The bridge now refuses every request, including the health endpoint, unless a shared 
secret is presented. The check is in-process, so it holds outside the reference compose 
file, and a missing secret and an incorrect one return the same response. A shared secret 
is replayable and has no rotation mechanism: mutual TLS is the stronger choice and is 
what a regulated deployment should use. Protecting the health endpoint means 
orchestrator liveness probes must carry the header, which is documented as a 
deployment requirement. The cost of the check is reported in §4.2.
On keeping this section. Reviewer 1 called the disclosure "a genuine strength of this 
submission" and asked that it be preserved essentially as-is. It is. What is added is 
Table 3, which Reviewer 2 asked for, the explicit non-penetration-test scope, which 
Reviewer 1 asked for, and the integrity-versus-confidentiality separation, which 
Reviewer 2 asked for.
3. Illustrative examples
3.1 Local development using docker-compose
The sidecar/docker-compose.yml  provisions a seeded MySQL 8.x instance and a bridge 
container, requiring no cloud account. All output below was produced from this 
configuration.
Listing 1. Start the local environment and verify table discovery. Listing 2. Retrieve the live 
MCP-annotated OpenAPI specification. Listing 3. Parameterized query and SQL injection 
blocking. — retained verbatim from the submitted manuscript; they still hold.
3.2 Deployment behind two gateways
This subsection replaces the submitted §3.2, which described a production deployment 
on the one platform that is not validated end to end.
9 / 20

The same unmodified bridge container was deployed behind Kong Gateway OSS 3.9.3 and 
behind Apache APISIX 3.13.0. Both carried an equivalent governed configuration: RS256 
token validation against a Keycloak 26 realm through each gateway's own JWT plugin, 
per-consumer rate limiting, and OpenTelemetry export. The two are equivalent in intent 
rather than identical in mechanism, because their plugin models and precedence rules 
differ by construction; that difference is what makes agreement between them 
informative rather than trivial. No vendor MCP proxy was exercised in either case. Kong's 
is available only in its commercial AI Gateway tier and requires a later release than the 
open-source line reaches, and Apache APISIX provides no OpenAPI-to-MCP translation. 
The MCP surface is produced by FastMCP 2.14.7, an Apache-2.0 OpenAPI-to-MCP server 
that ingests the bridge's generated specification, with each gateway proxying that 
stream.
A conformance run was recorded through each path, issuing tools/list and 
tools/call with an MCP client and capturing success, three denial classes and 
the emitted telemetry. Both paths produced the same eight tools, with the 
same names, parameter schemas and descriptions, and both returned the same 
tool error when the query validator rejected a statement. They differed on 
the other denial classes and on telemetry. The runs are archived under 
results/conformance/, and 4.1 states what they do and do not establish.
3.3 Platform validation status
Reviewer 2 asked for a table distinguishing what was tested from what is only 
documented. Three states are distinguished rather than two, because generator output 
and a running deployment are different things.
Table 4. Validation status by gateway platform
Platform Configuration 
emitted
Deployed 
and 
exercised
Conformance run 
recorded
Status
Kong Gateway 
OSS 3.9.3
Yes Yes tools/list, tools/call, 
three denial classes, 
spans
Validated end 
to end
Apache APISIX 
3.13.0
Yes Yes tools/list, tools/call, 
three denial classes, 
spans
Validated end 
to end
10 / 20

Platform Configuration 
emitted
Deployed 
and 
exercised
Conformance run 
recorded
Status
Apigee X Yes, held in 
golden tests
No No Generator 
output only
Azure API 
Management
Documented 
pattern only
No No Not 
attempted in 
this release
For Apigee X the generator emits a complete proxy bundle and the output is held in the 
repository's golden tests, but no bundle has been installed in an organisation and no run 
has been recorded against one. What the manuscript claims for that target is what its 
policy model permits, not what was observed. Azure API Management appeared in the 
submitted manuscript's platform list on the strength of a documented sidecar pattern; 
that claim is withdrawn here rather than carried forward unexercised.
4. Impact
4.1 Reproducible data access conditions, demonstrated
The submitted manuscript illustrated reproducibility with a hypothetical scenario in which 
a second research group imports the same configuration and obtains the same tool 
manifest. Reviewer 1 asked that it be labelled as illustrative, and Reviewer 3 asked for the 
claim to be demonstrated rather than explained by example. It is now demonstrated, and 
the hypothetical is removed rather than relabelled.
A single declaration of four access parameters — 
allowedTables=customers,orders,products , readOnly=true , maxRows=500 , 
queryTimeout=30  — was applied to one unmodified bridge container deployed behind 
two structurally different gateways. Both emitted the same eight-tool manifest: 
list_tables , run_query , and describe  and get_rows  per allowed table, with matching 
parameter schemas and descriptions.
This establishes less than it might appear, so the boundary is worth drawing. A recorded 
conformance run through both gateway paths found agreement on tool names, input 
schemas, success response shape, and the tool error returned when the query validator 
rejects a statement. It found disagreement elsewhere. Unauthenticated denials differ in 
message, rate-limited denials differ in both status and media type, one gateway returning 
11 / 20

structured JSON and the other an HTML error page, and the emitted telemetry differs in 
span count and in attribute keys. The claim this run supports is an identical tool manifest 
with differing error and telemetry behaviour, not identical governed behaviour. The 
stronger statement in §1.1, that the same declaration yields an identical audit record on 
any gateway, is withdrawn: it is not supported, and §4.2 explains why it cannot be. Both 
gateways are built on nginx and OpenResty, so they share an architectural lineage, and 
agreement across different families would be stronger evidence than this.
The research questions this enables are unchanged from the submitted version: empirical 
comparison of agent governance architectures across tool-access modalities, evaluation 
of how table-level constraints affect agent task completion, benchmarking of MCP tool-
use latency under varying policy configurations, and audit-log analysis for anomalous 
agent database access.
4.2 Improvement over existing practice, and what it costs
The submitted version claimed that no shared substrate exists for declaring database 
access policy across agentic AI experiments. That claim is withdrawn: it is stronger than 
the evidence supports, and several of the systems in Table 5 offer declarative 
configuration.
Table 5. Comparison of database-to-agent access approaches
GatewayDB-MCP 
v1.4.0
MCP Toolbox 
v1.20.0
FreePeak v1.15.1 db-mcp-
gateway v2.7.0
dbread 0.10.0 PostgREST
Policy plane None; delegated 
to the gateway
Own Own Own Own Own
Caller 
authentication
Gateway-
provided
OAuth 2.1 
resource server; 
JWT validated 
before tool 
execution
OIDC issuer, 
audience and 
scopes; shared 
bearer key when 
OIDC unset
SSO-gated Not 
established
JWT
Authorisation Gateway policy; 
table allowlist at 
discovery only
Scopes restrict 
reachable tools
Per-agent 
database 
allowlists; OIDC 
role grants; 
db:read, 
db:write, 
db:admin
Read-only 
enforcement
In-process 
guard
DB roles 
and RLS
12 / 20

GatewayDB-MCP 
v1.4.0
MCP Toolbox 
v1.20.0
FreePeak v1.15.1 db-mcp-
gateway v2.7.0
dbread 0.10.0 PostgREST
Audit Gateway-
provided, 
OpenTelemetry
OpenTelemetry 
traces and 
metrics; audit 
record not 
established
JSONL, one 
record per 
statement, 
including 
rejected 
attempts
Audited, 
synchronous 
write
Not 
established
Via DB 
logging
Rate limiting Gateway-
provided
Not established max_rows and 
query_timeout
Not 
established
Not 
established
Not built in
Resource caps maxRows, query 
timeout
Not established max_rows, 
query_timeout
Not 
established
Not 
established
Via DB 
settings
Engines MySQL, 
PostgreSQL, SQL 
Server, MariaDB
Ten or more, 
managed and 
self-hosted
MySQL, 
PostgreSQL, 
TimescaleDB
Postgres, 
MySQL, 
MongoDB
Not 
established
PostgreSQL 
only
Published 
overhead 
measurement
Proxy and policy 
separated, this 
article
Not established Not established Gateway 
versus direct, 
p50/p95/p99, 
including auth 
and audit write
In-process 
guard 
percentiles; 
DB round trip 
excluded
Not 
established
Table 5 is generated from docs/related-work/sources.yaml, in which every cell records the 
quotation or configuration key supporting it, the release inspected and the date fetched. 
"Not established" means no supporting text was found in the pages read, which is weaker 
than establishing absence; these projects develop quickly and a capability may exist 
without being documented where we looked. Readers relying on any cell for a 
deployment decision should confirm it against the project directly. The final row states 
what these projects publish and is not a priority claim. Gateway overhead for MCP has 
been measured elsewhere, most substantially by Li et al. [29] in a production deployment 
that likewise consolidates access control at the gateway; their scope is general tool 
access rather than database access, and their breakdown separates session management 
from protocol pipeline rather than isolating policy execution, with authentication 
attributed to existing load-balancer components and no figure given. The open-source 
harnesses listed above report gateway-versus-direct totals. The decomposition reported 
here is a different cut of the cost, not a prior claim on it.
The distinguishing row is the first. Every other system supplies its own authorisation 
model and its own audit control plane, and several are more expressive for it: binding tool 
invocation to token claims, or enforcing row-level access, is beyond what a generic 
gateway policy chain reaches. Where an application needs per-claim data access, or the 
deployment operates no gateway, one of those systems is the better choice.
13 / 20

The case for delegation applies to a specific and common situation: an organisation 
already operating a certified API gateway, whose controls are already audited, that would 
prefer not to certify a second control plane for each agent integration. There the relevant 
cost is certification surface rather than implementation quality, and removing the control 
plane removes the surface.
Whether that is practical turns on what delegation costs. Measured on a single-host 
harness with the load generator, both gateways and the database co-located, policy 
execution adds 0.23 to 0.26 ms per request on Kong and 0.21 to 0.26 ms on APISIX, on 
request paths of 0.4 to 1.2 ms. The proxy hop itself accounts for a further 0.15 to 0.18 ms on 
Kong and 0.16 to 0.22 ms on APISIX; one range does not describe both. Every latency 
figure reported here was measured against MySQL 8.0 and none against the other 
supported engines. These are differences between arms on one machine rather than 
absolute production figures, and under concurrency the two gateways diverge, so the 
single-user measurement is the one to rely on. The shared-secret check described in 
§2.2.2 was measured separately against an unauthenticated baseline: median cost falls at 
or below the harness noise floor for three of four operations, tail deltas are positive for all 
four at both p95 and p99, and every repeat envelope crosses zero, so no stable cost is 
established. The figures above were measured on a path without that check. The full 
eight-arm design, the sample counts and the complete run corpus are in the archived 
artifact.
Table 6. Per-request cost of proxying and of policy execution, single-user concurrency, 
p50 in milliseconds
Operation Direct baseline Kong Δ proxy Kong Δ policy APISIX Δ proxy APISIX Δ policy
list_tables 0.49 +0.16 +0.24 +0.18 +0.26
describe_schema 1.22 +0.18 +0.26 +0.22 +0.26
get_rows 0.42 +0.16 +0.23 +0.16 +0.21
run_query 1.06 +0.15 +0.24 +0.17 +0.26
The policy cost is near-constant across a threefold range of baseline latencies, and the 
two gateways agree within 0.02 ms at single-user concurrency. Under load they do not: at 
ten and fifty virtual users the two diverge by factors of 3.4 and 4.1 respectively. That 
divergence is an upper bound on the implementation difference rather than a 
measurement of it, because a gateway consuming more CPU per request is penalised 
14 / 20

more than proportionally on a saturated single host. Separating policy execution from 
resource contention would require the gateway on separate hardware, which this 
evaluation did not have.
[FIGURE 3 HERE — Fig4_governance_overhead.png, renumbered]
Fig. 3. Governance overhead. (a) Per-request cost at single-user concurrency, p50, 
decomposed into the proxy hop and policy execution for each gateway. (b) Policy 
cost at p50 and p95 against concurrency, log scale: the gateways converge within 
0.02 ms at one virtual user and diverge by a factor of 4.1 at fifty.
Delegation also has a boundary, and it is not where one would expect. A recorded 
conformance run found that when the query validator rejects a statement, both gateways 
record the session as a successful HTTP transaction and the rejection never appears as an 
error status in the gateway audit record. The reason is structural rather than particular to 
either gateway: the Model Context Protocol returns tool errors inside successful HTTP 
responses, while gateway audit operates at the HTTP layer. An operator relying on 
gateway audit as the compliance record for agent database access will not observe tool-
level denials, and must capture them at the tool layer instead. Delegation transfers 
authentication, rate limiting and transport-level audit; it does not transfer the record of an 
authorisation decision taken above the transport.
4.3 Adoption and community
No external adoption metrics are yet available. The repository shows no stars, forks or 
watchers, and the author is aware of no deployment outside this project. One practitioner 
with enterprise API gateway expertise reviewed the framework architecture and 
contributed to the repository; that review was internal to the project and is 
acknowledged below.
The repository is structured for community contribution, with CONTRIBUTING.md, 
SECURITY.md, CODE_OF_CONDUCT.md, CODEOWNERS, a 70 per cent coverage CI gate, 
a 27-label issue taxonomy and seed issues carrying acceptance criteria. Those are 
readiness signals rather than adoption signals, and are listed here after the absence of 
adoption rather than before it.
A companion preprint is available on SSRN [16]. It has not been peer reviewed, describes 
an earlier release, and was revised in December 2026 to withdraw two claims corrected 
here.
15 / 20

5. Conclusions
GatewayDB-MCP provides a configuration-driven bridge from JDBC relational databases 
[15] to enterprise API gateway MCP tool endpoints [6], for research groups requiring 
reproducible governed database tool access and for regulated deployments requiring 
agent database access within existing gateway governance infrastructure [3].
The framework implements no governance of its own. A declaration of a few 
parameters produces the same eight-tool manifest behind two gateways, Kong 
Gateway 3.9 and Apache APISIX 3.13, both validated end to end; policy 
execution costs 0.21 to 0.26 ms per request against MySQL on that harness. 
Five defence layers are documented and 46 of 47 regression payloads are 
blocked at Layer 4, the single residual being a file-read function contained 
by database engine configuration rather than by the framework. A 
confidentiality exposure on the query endpoint remains open and is described 
in 2.2.2 with its interim mitigation. Two boundaries are reported alongside 
the result: the bridge must not be reachable except through the gateway, 
which the reference deployment now enforces, and tool-level denials do not 
appear in gateway audit records because the protocol returns them inside 
successful HTTP transactions.
Released under Apache 2.0 at github.com/open-gw/gateway-db-mcp with a permanent 
Zenodo archive (concept DOI 10.5281/zenodo.20174425). Planned work is the Apache 
Calcite [14] AST-based validator that closes the gap in 2.2.2, mutual TLS in place of the 
shared secret on the gateway-to-bridge path, tool-layer capture of authorisation 
decisions so that denials reach an audit record, and measurement against engines other 
than MySQL and against a gateway outside the nginx and OpenResty family.
Declarations
Declaration of generative AI and AI-assisted technologies in the writing process
The author used large language model tools throughout manuscript preparation, 
including structural drafting, construction of tables from supplied data, and revision in 
response to review. All technical claims, measurements and security analysis originate 
from the author's own work and from runs recorded in the public artifact; every figure in 
this article traces to a committed file in that archive. AI-assisted passages were verified 
16 / 20

against those artifacts before inclusion, and claims that could not be verified were 
removed. The author accepts full responsibility for the accuracy and integrity of all 
content.
CRediT authorship contribution statement
Rinu Dhanaraj: Conceptualization, Methodology, Software, Validation, Formal analysis, 
Writing — original draft, Writing — review and editing.
Declaration of competing interest
The author declares no competing interests. No external funding was received for this 
research. The software is not affiliated with any commercial product or vendor, and the 
author has no commercial relationship with the open-source gateway projects measured 
here.
Acknowledgements
The author thanks Rohith (open-gw contributor) for technical review of the deployment 
architecture and contribution to the open-source repository, and acknowledges the 
open-source communities behind HikariCP [11], Apache Maven, Kong Gateway and 
Apache APISIX.
Data availability
All software, source code, unit tests, deployment guides and database-specific 
configuration examples are available at github.com/open-gw/gateway-db-mcp under the 
Apache 2.0 licence. A permanent archive is at doi.org/10.5281/zenodo.20174425, a concept 
DOI resolving to the latest version; the results reported here were produced from v1.4.0.
An earlier version of this work was deposited as a preprint on SSRN [16]. It has not been 
peer reviewed and describes the software at an earlier release. That deposit was revised 
in December 2026 to correct its Layer 4 interception figure and to withdraw a claim of 
complete residual coverage at Layer 1; readers comparing it with this article will find those 
differences and a revision note recording them.
17 / 20

Figures
Three figures, two already drawn. Placement and actions below; the spec is for the one 
that needs redrawing.
Figure Placement Asset Action
Fig. 1 — Request 
pipeline and 
deployment 
modes
§2.1 Fig1_pipeline_deployment.png Redraw. Panels (b) 
and (c) show 
Apigee embedded 
execution and a 
Kong/Azure 
sidecar chain. The 
validated pair is 
now Kong and 
APISIX
Fig. 2 — Five-
layer security 
model
§2.2.2 Fig2_security_model.png Reuse as is. Panel 
(c) already shows 
the six residual 
payloads 
contained by the 
mandatory floor, 
which is exactly 
what §2.2.2 now 
argues
Fig. 3 — 
Governance 
overhead
§4.2 Fig4_governance_overhead.png  
from the Access manuscript
Reuse, 
renumbered. This 
is the results 
exhibit and it 
carries the §4.2 
argument on its 
own
Spec for the redrawn Figure 1
Three panels, same visual language as the current figure.
(a) End-to-end flow, unchanged in structure: MCP client, then the gateway policy plane 
(OAuth 2.1, rate limiting, protocol adapter, OTel audit), then the deployment adapter, then 
the shared bridge runtime (CalloutConfig, ConnectionManager, OperationRouter, 
18 / 20

QueryValidator, GenerateOpenAPI), then the database layer with the mandatory read-
only floor. Change the deployment-adapter box so its two modes read sidecar mode 
(validated) and embedded mode (generator output only), so the panel carries the §3.3 
distinction rather than contradicting it.
(b) Kong Gateway 3.9 sidecar chain: OAuth 2.1 validation, rate-limiting plugin, HTTP proxy 
to the bridge container, OTel export. Label the panel "validated end to end".
(c) Apache APISIX 3.13 sidecar chain: the same four stages through APISIX's own plugin 
model, labelled "validated end to end". The point of showing both is that the plugin models 
and precedence rules differ while the emitted manifest does not, so draw the two chains 
as visibly different shapes reaching the same bridge container.
Drop the Apigee embedded panel from Figure 1. It belongs in §3.3's table now that it is 
unexercised, not in the architecture figure.
Resolution
The current PNGs are 200 dpi. Regenerate the line art at 600 dpi before upload, and run 
make_fig4.py  with a raised dpi  for Figure 3.
References
The submitted list carried 17 entries. Three change and two are added; the rest stand, with 
access dates to be re-verified before upload.
Ref Change
[4] FreePeak/db-mcp-server Entry stands; the characterisation of it in §1.2 is 
corrected
[8] Kong Inc. Was cited at v3.12 from the AI MCP Proxy plugin 
docs. Change to Kong Gateway 3.9 OSS, the 
version actually deployed
[16] SSRN preprint Stands, and is now also cited in Data availability 
rather than only in §4.3
19 / 20

Ref Change
[19] HAL deposit Do not cite. Reviewer 1's point 10 reported that 
the cover letter disclosed preprints on SSRN and 
HAL. No HAL deposit exists. The claim must not 
be repeated in the new cover letter, and any 
reference to it must be pulled from 
docs/manuscript/references.md
[20] Apache APISIX New. Apache Software Foundation, Apache APISIX 
documentation v3.13
Checks before upload
Every URL opened and its access date set to the date opened, not carried forward
Reference [2] Toolformer: the submitted entry gives Proc. NeurIPS 2023; confirm 
volume and DOI
Reference [18] MCP Toolbox: add if §1.2's description of it is retained, since the 
submitted list cited CentralMind and FreePeak but not Toolbox
Zenodo DOI identical in Table 1 C2, §5, Data availability and the repository README
No reference anywhere to ICSA, SPE or IEEE Access
Reference numbering. The numbers above follow the submitted manuscript so the 
two can be compared. Renumber in sequence once §1.2 is final, since adding the 
Toolbox entry shifts everything after it.
20 / 20