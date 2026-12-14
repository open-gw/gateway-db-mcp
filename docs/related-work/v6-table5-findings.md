# V6 — Table 5 sourcing findings

Inspection follow-up 2026-12-14. Quotations dated in `sources.yaml`
(`inspection_date: 2026-12-13`; V6 notes appended 2026-12-14). Manuscript
body **not** edited here.

## FreePeak rate-limit cell — **refuted** (as printed in OSP Table 5)

OSP Table 5 “Rate limiting” for FreePeak v1.15.1: `max_rows and query_timeout`.

v1.15.1 README re-fetch: **no** rate-limit / throttle language. Those keys are
**row and timeout limits** (already the Resource caps / `limits` column in
`sources.yaml`). Correct Rate limiting cell: **Not established**.

## dbread 0.10.0 — **rate limit established** in docs

Re-read commit `0afddab2d1442d3b27b9a5a06e223d58d6183a0e` README:

- `rate_limit_per_min: 60` (example)
- Layer 2: “Rate limit + `statement_timeout`”

OSP Table 5 Rate limiting for dbread (“Not established”) is **wrong** relative
to that documentation. Set to the documented key (and keep caps separate).

## CentralMind column — **not determinable** from this matrix / **§1.2 overclaim**

§1.2: “CentralMind/Gateway [17], PostgREST [13] and three closer analogues …
are compared in Table 5.”

OSP Table 5 columns: GatewayDB-MCP, MCP Toolbox, FreePeak, db-mcp-gateway,
dbread, PostgREST — **no CentralMind column**.

`sources.yaml` now records CentralMind as `include: false` with omit reason.
**Remove** the §1.2 claim that CentralMind is compared in Table 5, **or** add
a fully quoted CentralMind column in a follow-up (not done in V6).

## PostgREST column — manuscript vs sources mismatch

OSP Table 5 includes PostgREST; generated `comparison.md` from `sources.yaml`
does **not**. PostgREST added as `include: false`. Author: source cells or
drop the column.

## “Three closer analogues” count — **refuted** as written

OSP §1.2 cites “three closer analogues … [20,21]” but the OSP reference list
maps [20]=db-mcp-gateway and [21]=dbread — **two** systems, two refs.

`sources.yaml` included analogues: db-mcp-gateway, dbread, safedb-narekmalk,
safedb-panhong (**four** if counting both safedb repos).

Reconcile count and citations (two with [20,21], or three/four with matching
refs). Do not leave “three” with two brackets.

## Apigee `x-mcp-tool` attribution — **not established**

OSP §2.1: “`x-mcp-tool` extension annotations, which are an Apigee X convention.”

V6 checks: Apigee MCP documentation URLs under cloud.google.com/apigee returned
HTTP 404 for several guessed paths; Google Cloud site search for `x-mcp-tool`
did not surface a documentation hit establishing that name as an Apigee
convention. Repository code emits `x-mcp-tool` for import convenience; FastMCP
ignores it and uses `operationId`.

**Remove** “which are an Apigee X convention” unless the author supplies a
dated primary Apigee quotation. Safe rewrite: annotations carried for
platforms that read them; converter used here ignores them.

## Manuscript sentences that must come out / be rewritten (author edit)

1. FreePeak Rate limiting cell text `max_rows and query_timeout`.
2. dbread Rate limiting cell `Not established` (replace with sourced rate limit).
3. §1.2 “CentralMind/Gateway [17], PostgREST [13] and three closer analogues …
   [20,21] are compared in Table 5.” — fix membership and count.
4. §2.1 “which are an Apigee X convention.”
5. Any claim that Table 5 is generated solely from `sources.yaml` while the
   printed table still includes unsourced PostgREST / omits safedb rows /
   invents FreePeak rate limits — reconcile table to the YAML or stop saying
   it is generated from that file alone.
