# W4 integrity pass — complete

Manuscript source: `docs/manuscript/GatewayDB-MCP-SoftwareX-OSP-revised-draft.pdf`
(original title: `GatewayDB-MCP — SoftwareX OSP, revised draft.pdf`; sibling tree
`/Users/rinudhanaraj/m3pro/workspace/gateway-db-mcp`, separate clone of open-gw/gateway-db-mcp).

Working copy with named W4 edits: `docs/manuscript/osp-revised-draft.extracted.md`.
PDF was not edited in place; W5 converts from the working copy.

## Named edits

### Deleted author notes (W4 list)
- Note on the abstract (W4: Note on)
- Sourcing. (W4)
- Outstanding. / before submission (W4)

### Already correct in source (no change)
- C1 v1.5.0: True
- C2 version DOI 25161940: True
- C2 concept DOI: True
- AI declaration exact start: True
- practitioner internal wording: True
- independently evaluated (should be absent): False
- remaining "my reconstruction": False
- remaining "placeholder": False
- remaining "Raised by": False
- remaining "must be replaced": False

C1 was already **v1.5.0**; C2 already carries version DOI
`10.5281/zenodo.25161940` primary and concept `10.5281/zenodo.20174425` secondary.
Generative-AI declaration already matched the verbatim W4 text.
§4.3 practitioner sentence already used the internal-review wording.
§4.2 already states latency figures were measured on a path without the shared-secret check.

### Note-shaped text left for author / W5 (not on W4 deletion list)
- Two changes to watch
- On keeping this section
- Table 3 must be regenerated
- Figures action table / Spec for redraw
- Checks before upload
- Reference numbering note
- Revision banner
- This subsection replaces

## Grep hits (W4 step 5) — do not auto-correct

Patterns: `41`, `six residual`, `OAuth 2.1`, `six-parameter`, `Azure API Management`, `Apigee`.

### `41` — 3 hit(s)
- L234: Total 47 41 (87%) 6
- L236: with category labels taken from the corpus file's own. The earlier 41 of
- L239: expectation annotations is 41, which is where it came from. Every number

### `six residual` — 1 hit(s)
- L725: the six residual

### `OAuth 2.1` — 5 hit(s)
- L105: server that implements OAuth 2.1 and validates JWT bearer tokens before tool execution,
- L186: Layer 2, gateway authentication. OAuth 2.1 token validation by the gateway.
- L439: OAuth 2.1
- L747: (OAuth 2.1, rate limiting, protocol adapter, OTel audit), then the deployment adapter, then
- L755: (b) Kong Gateway 3.9 sidecar chain: OAuth 2.1 validation, rate-limiting plugin, HTTP proxy

### `six-parameter` — 0 hit(s)

### `Azure API Management` — 1 hit(s)
- L384: policy model permits, not what was observed. Azure API Management appeared in the

### `Apigee` — 5 hit(s)
- L158: extension annotations, which are an Apigee X convention: the converter
- L370: Apigee X Yes, held in
- L381: For Apigee X the generator emits a complete proxy bundle and the output is held in the
- L713: Apigee embedded
- L761: Drop the Apigee embedded panel from Figure 1. It belongs in §3.3's table now that it is
