# W4 integrity pass — blocker

W4 requires the manuscript source committed under `docs/manuscript/`.
That source is **not** in this repository.

## Searched

- This repo: `docs/manuscript/` (tasks, Table 3, figures, `references.md`);
  `**/*.tex` — none; no IEEE Access / SoftwareX body.
- Local draft found (not committed):
  `/Users/rinudhanaraj/Downloads/EB1A/GatewayDB-MCP/Rewrite-09032026-GatewayDB-MCP-EmpiricalData/IEEEAccess - Rejected/IEEE_Access_submission-CR/access_manuscript.tex`

That file is the IEEE Access camera-ready for this project. It was **not**
copied into the repo: it is labelled a rejected Access submission, it has
no Table 1 C1/C2, no §4.3 practitioner sentence, and committing it would
invent a current paper tree. Named W4 body edits were therefore **not**
applied. No Table 1 DOI fragment exists in `docs/manuscript/` to patch.

The practitioner sentence appears only as a quote in a SoftwareX review
note (`SoftwareX - rejected/GatewayDB-MCP-SoftwareX-Review-Final.md` §5.2),
not in a manuscript source.

## Named edits (not applied)

1. Inline revision notes (`my reconstruction`, `placeholder`, `Note on`,
   `Sourcing.`, `Outstanding.`, `Raised by`, `must be replaced`,
   `before submission`): **no hits** in the Access `.tex`. Extra note-like
   text not on that list was not deleted (none scanned in-repo).
2. Generative-AI declaration: Access `.tex` has a different §*Declaration
   of Generative AI* (around L910–912). Not replaced (manuscript not
   committed).
3. §4.3 practitioner sentence: **absent** from the Access `.tex`.
4. Table 1 C1/C2 → v1.5.0 / version DOI `10.5281/zenodo.25161940`: **absent**.
5. §4.2 latency-without-shared-secret: not rewritten (no committed body).

---

## Grep hits (W4 step 5) — do not auto-correct

Patterns: `41`, `six residual`, `OAuth 2.1`, `six-parameter`,
`Azure API Management`, `Apigee`.

### A. In this repository (`docs/manuscript/`)

There is no manuscript body. Hits in supporting files:

**`docs/manuscript/references.md`**

- L34 `[9]` Apigee X MCP proxy URL (404).
- L38 `[11]` Azure API Management MCP servers.
- L101 mapping row Apigee.
- L103 mapping row Azure API Management.

**`docs/manuscript/tasks.md`**

- L74 Remove Apigee embedded panel (W3 spec).
- L98 claims that still describe v1.4.0, 41 of 47, or six (W4 spec).

**`docs/manuscript/figures/make_fig2.py`** (Figure 2 generator; still
encodes the superseded 41/47 Layer 4 figure)

- L80 `OAuth 2.1 verify token`
- L82 `Blocks 41/47 regression payloads (87%)`
- L118–119 `x + 0.41` (layout coordinates, not the OWASP count)
- L124 `41/47 blocked at Layer 4 (87%)`

**`docs/manuscript/figures/make_fig1.py`**

- L91 `JWT / OAuth 2.1`
- L4, L115 Apigee mentioned as documented / not a measured arm

### B. Local Access `.tex` (not in repo) — every match

File: `.../IEEEAccess - Rejected/IEEE_Access_submission-CR/access_manuscript.tex`

| Line | Pattern | Context |
| --- | --- | --- |
| 47 | OAuth 2.1 | Google's MCP Toolbox … operates as an OAuth 2.1 resource server |
| 96 | OAuth 2.1 | … implements the MCP Authorization specification as an OAuth 2.1 resource server … |
| 116 | OAuth 2.1 | Authentication & Gateway-provided & OAuth 2.1, OIDC, IAM … |
| 120 | Apigee | … annotated with `x-mcp-tool` for Apigee X … |
| 151 | Apigee | embedded mode, available on Apigee X |
| 155 | Apigee | Fig. 1 caption: (b) Embedded execution on Apigee X |
| 174 | 41 of 47; six payloads | Layer 4 validator: … 41 of 47 regression payloads blocked. (c) … six payloads |
| 181 | OAuth 2.1 | Layer 2: OAuth 2.1 token validation performed by the gateway [9], [10], [11] |
| 185 | 41 of 47; six residual | heuristic blocks 41 of 47, or 87 per cent. The six residual payloads comprise … |
| 193 | six residual | All six residual Layer 4 payloads issue read-only SELECT operations |
| 288 | Apigee | Listing 3 OpenAPI description: Import into Apigee X / Kong / |
| 330 | Apigee | Embedded mode on Apigee X requires an Apigee X organisation … |
| 349 | Apigee | Apigee X (embedded) & Deployment documented; not validated |
| 350 | Azure API Management | Azure API Management & Deployment documented; not validated |
| 453 | Apigee; Azure API Management | Apigee X and Azure API Management both do and neither can be used without a commercial account |
| 561 | six-parameter; Apigee | identical six-parameter declaration … `x-mcp-tool` … is an Apigee X convention |
| 588, 607, 655 | 41 | latency cells `0.42 [0.41--0.43]` / `0.41-0.43` (not the OWASP count) |
| 787 | 41 | never fell below 41.4 ms (response-write stall) |
| 795 | 41 | a 41 per cent spread (unbounded trace store) |
| 819 | Apigee; Azure API Management | Apigee X and Azure API Management are documented deployment targets but were not measured |
| 857 | OAuth 2.1 | Gateway, OAuth 2.1 token validation |
| 878 | six | closes the six documented bypass categories |
| 952 | Apigee | bibitem ref9 Apigee X MCP proxy |
| 956 | Azure API Management | bibitem ref11 |

Phrase `six residual` exactly: L185, L193. Related: L174 six payloads; L878 six documented bypass categories.

Unrelated numeric `41` also at L588, L607, L655, L787, L795.

## Uncommitted extras that look like notes (Access `.tex`)

Not on the deletion list; **not deleted**:

- L330 “a constraint worth stating because it was not validated here”
- L185 “The suite was revised after the preprint [24]…”
- L912 AI declaration pointing at “Section V-H”
