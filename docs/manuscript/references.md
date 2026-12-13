# IEEE reference list (v1.5.0)

Numbered IEEE-style list for the camera-ready pass. Bibliographic
versions for comparison-table systems are taken from
`docs/related-work/sources.yaml` (inspection date 2026-12-13) so this
list cannot disagree with that table. The software archive citation is
**v1.5.0** (version DOI primary), as required for this pass.

Every URL below was opened with HTTP HEAD or GET on **2026-12-13**
(UTC) during W2 (PR #55), except [9], which was reopened on **2026-12-13**
during W2b after the MCP-proxy URL 404'd. Access dates are those fetch
dates. They are not carried forward from the IEEE Access camera-ready
bibliography.

Unresolved fetches are listed after the mapping. No archive.org
substitution was made.

W2b (this file): HAL `hal-05622597` was **deleted**, not retained as a
placeholder. No HAL deposit is known to exist; W2's GET 200 was a bot-check
interstitial and the HAL search API returned zero documents. Li et al. is
**kept** because W2 traced it to T8 `sources.yaml` and opened Crossref and
arXiv (ACM HTML 403). See the mapping and the W2-open checklist.

---

[1] S. Yao et al., "ReAct: Synergizing reasoning and acting in language models," in *Proc. ICLR*, 2023, doi: 10.48550/arXiv.2210.03629.

[2] T. Schick et al., "Toolformer: Language models can teach themselves to use tools," in *Proc. NeurIPS*, 2023, doi: 10.48550/arXiv.2302.04761.

[3] NIST, *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*, NIST AI 100-1, Jan. 2023, doi: 10.6028/NIST.AI.100-1.

[4] Anthropic, "Model Context Protocol specification." [Online]. Available: https://modelcontextprotocol.io/specification. [Accessed: Dec. 13, 2026]. (Fetch redirected to https://modelcontextprotocol.io/specification/2026-07-28.)

[5] Google, "MCP Toolbox for Databases," v1.20.0. [Online]. Available: https://github.com/googleapis/mcp-toolbox/releases/tag/v1.20.0. [Accessed: Dec. 13, 2026]. Repository: https://github.com/googleapis/mcp-toolbox. Documentation: https://mcp-toolbox.dev/. (`sources.yaml` system `mcp-toolbox`; not `genai-toolbox`.)

[6] CentralMind, "Gateway: Universal MCP server for databases." [Online]. Available: https://github.com/centralmind/gateway. [Accessed: Dec. 13, 2026].

[7] FreePeak, "db-mcp-server: A multi-database MCP server," v1.15.1. [Online]. Available: https://github.com/FreePeak/db-mcp-server/releases/tag/v1.15.1. [Accessed: Dec. 13, 2026]. Repository: https://github.com/FreePeak/db-mcp-server. (`sources.yaml` system `freepeak`.)

[8] OpenAPI Initiative, *OpenAPI Specification 3.0.3*, 2021. [Online]. Available: https://spec.openapis.org/oas/v3.0.3. [Accessed: Dec. 13, 2026].

[9] Google Cloud, "JavaCallout policy," Apigee. [Online]. Available: https://cloud.google.com/apigee/docs/api-platform/reference/policies/java-callout-policy. [Accessed: Dec. 13, 2026]. (W2b: this GET returned HTTP 200 and redirected to `https://docs.cloud.google.com/apigee/docs/api-platform/reference/policies/java-callout-policy`. It replaces the W2 URL `https://cloud.google.com/apigee/docs/api-platform/develop/mcp-proxy`, which 404'd. No live "Create an MCP proxy" product page was found. This entry now cites the Java Callout policy used by the embedded Apigee deployment, not an MCP-proxy wizard.)

[10] Kong Inc., "Kong Gateway OSS 3.9.3." [Online]. Available: https://github.com/Kong/kong/releases/tag/3.9.3. [Accessed: Dec. 13, 2026]. This entry cites the open-source gateway release used in the v1.5.0 evaluation (`kong version` 3.9.3; image `kong:3.9`). It does **not** cite the Kong AI MCP Proxy plugin documentation.

[11] Microsoft, "MCP servers in Azure API Management," Microsoft Learn. [Online]. Available: https://learn.microsoft.com/en-us/azure/api-management/mcp-server-overview. [Accessed: Dec. 13, 2026].

[12] PostgREST Authors, *PostgREST Documentation*. [Online]. Available: https://postgrest.org. [Accessed: Dec. 13, 2026]. (Fetch redirected to https://docs.postgrest.org/en/v16/.)

[13] JumpMasters, "Portcullis: A security gateway for the Model Context Protocol," v0.1.0, Jun. 2026. [Online]. Available: https://github.com/JumpMasters/portcullis. [Accessed: Dec. 13, 2026].

[14] G. Hohpe and B. Woolf, *Enterprise Integration Patterns*. Boston, MA, USA: Addison-Wesley, 2003.

[15] Oracle Corporation, *Java Database Connectivity (JDBC) API Specification v4.3*, 2017.

[16] OWASP Foundation, "SQL Injection Prevention Cheat Sheet," 2023. [Online]. Available: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html. [Accessed: Dec. 13, 2026].

[17] E. Begoli, J. Camacho-Rodríguez, J. Hyde, M. J. Mior, and D. Lemire, "Apache Calcite: A foundational framework for optimized query processing over heterogeneous data sources," in *Proc. ACM SIGMOD*, 2018, doi: 10.1145/3183713.3190662.

[18] B. Wooldridge, "HikariCP: A high-performance JDBC connection pool." [Online]. Available: https://github.com/brettwooldridge/HikariCP. [Accessed: Dec. 13, 2026].

[19] R. Dhanaraj, "GatewayDB-MCP: A Configuration-Driven Bridge from JDBC Databases to MCP Tool Endpoints in Enterprise API Gateways," version v1.5.0, Zenodo, Dec. 13, 2026, doi: 10.5281/zenodo.25161940 (version DOI, primary). Concept DOI: 10.5281/zenodo.20174425 (secondary). [Online]. Available: https://doi.org/10.5281/zenodo.25161940. [Accessed: Dec. 13, 2026]. GitHub tag: https://github.com/open-gw/gateway-db-mcp/releases/tag/v1.5.0. (`sources.yaml` inspects this repository at **v1.4.0** for the comparison table; the archive citation required for this list is v1.5.0.)

[20] Apache Software Foundation, "Apache APISIX," 3.13.0. [Online]. Available: https://github.com/apache/apisix/releases/tag/3.13.0. [Accessed: Dec. 13, 2026]. Project site: https://apisix.apache.org.

[21] Kong Inc., "Kong Gateway." [Online]. Available: https://github.com/Kong/kong. [Accessed: Dec. 13, 2026]. The evaluated OSS release is [10].

[22] J. Lowin, "FastMCP: The fast, Pythonic way to build MCP servers and clients," v2.14.7. [Online]. Available: https://github.com/PrefectHQ/fastmcp/releases/tag/v2.14.7. [Accessed: Dec. 13, 2026]. Repository: https://github.com/PrefectHQ/fastmcp (https://github.com/jlowin/fastmcp redirects here).

[23] Grafana Labs, "k6: A modern load testing tool." [Online]. Available: https://github.com/grafana/k6. [Accessed: Dec. 13, 2026].

[24] R. Dhanaraj, "GatewayDB-MCP: A Configuration-Driven Bridge from JDBC Databases to MCP Tool Endpoints in Enterprise API Gateways -Design, Implementation, and Evaluation," SSRN preprint 6763918, 2026, doi: 10.2139/ssrn.6763918. [Online]. Available: https://doi.org/10.2139/ssrn.6763918. [Accessed: Dec. 13, 2026]. (SSRN HTML landing returned HTTP 403 to this client; DOI content negotiation succeeded. See unresolved list. No HAL sibling.)

[25] developerz-ai, "db-mcp-gateway," v2.7.0. [Online]. Available: https://github.com/developerz-ai/db-mcp-gateway/releases/tag/v2.7.0. [Accessed: Dec. 13, 2026]. Repository: https://github.com/developerz-ai/db-mcp-gateway. (`sources.yaml` system `db-mcp-gateway`; T8 analogue.)

[26] "dbread," version 0.10.0 at commit `0afddab2d1442d3b27b9a5a06e223d58d6183a0e`. [Online]. Available: https://github.com/tvtdev94/dbread. [Accessed: Dec. 13, 2026]. (`sources.yaml` system `dbread`; T8 analogue. Newest GitHub release tag listed in that file is v0.7.3, behind the inspected commit.)

[27] narekmalk, "safedb-mcp," v0.5.0, commit `dab5ab01b93f26586184fde3c00f41378318cf79`. [Online]. Available: https://github.com/narekmalk/safedb-mcp. [Accessed: Dec. 13, 2026]. (`sources.yaml` system `safedb-narekmalk`; T8 analogue.)

[28] panhong2025, "safedb-mcp," version 1.0.0 at commit `490af18445823bdf76172a6267db802566951925`. [Online]. Available: https://github.com/panhong2025/safedb-mcp. [Accessed: Dec. 13, 2026]. (`sources.yaml` system `safedb-panhong`; T8 analogue. Same name as [27], separate repository.)

[29] M. Li et al., "Scaling LLM Agent Tool Access: The MCP Gateway," in *Proc. 2026 ACM SIGOPS Annu. Tech. Conf. (SIGOPS ATC)*, 2026, doi: 10.1145/3828523.3857007. arXiv:2607.15593. Provenance: T8 `docs/related-work/sources.yaml` literature entry (commit `494c834`, branch `t8-competitor-matrix`), title quoted there as `Li et al., Scaling LLM Agent Tool Access: The MCP Gateway, ACM SIGOPS ATC 2026`, URL `https://doi.org/10.1145/3828523.3857007`. W2 (PR #55) listed this as [30] and recorded ACM HTML HTTP 403, Crossref HTTP 200, and `https://arxiv.org/abs/2607.15593v2` HTTP 200. Kept because those W2 opens succeeded for Crossref and arXiv.

---

## Old → new numbering

Prior numbered list found in the IEEE Access camera-ready source (not in this
repository):

`/Users/rinudhanaraj/Downloads/EB1A/GatewayDB-MCP/Rewrite-09032026-GatewayDB-MCP-EmpiricalData/IEEEAccess - Rejected/IEEE_Access_submission-CR/access_manuscript.tex`
(`thebibliography`, `\bibitem{ref1}` … `\bibitem{ref24}`).

That path is the **rejected** IEEE Access manuscript, not the current OSP
(the OSP is not in this repository). Do not treat it as the camera-ready
source for this pass.

No numbered IEEE list existed under `docs/manuscript/` in the repository
before W2 (`docs/manuscript/references.md`, PR #55). W2b numbers below are
relative to Access CR [1]–[24] and to the W2 list [25]–[30].

| Access CR | W2 (PR #55) | W2b (this file) | Change |
| --- | --- | --- | --- |
| [1] ReAct | [1] | [1] | Access date / DOI fetch only |
| [2] Toolformer | [2] | [2] | Access date / DOI fetch only |
| [3] NIST AI RMF 1.0 | [3] | [3] | Access date / DOI fetch only |
| [4] MCP specification | [4] | [4] | Access date 2026-12-13 |
| [5] MCP Toolbox (googleapis/mcp-toolbox, unversioned) | [5] | [5] | **v1.20.0**; repo `googleapis/mcp-toolbox` |
| [6] CentralMind Gateway | [6] | [6] | Access date 2026-12-13 |
| [7] FreePeak/db-mcp-server (unversioned) | [7] | [7] | **v1.15.1** |
| [8] OpenAPI 3.0.3 | [8] | [8] | Access date 2026-12-13 |
| [9] Apigee X MCP proxy (`…/develop/mcp-proxy`) | [9] (404 retained) | [9] | **W2b:** MCP-proxy URL still 404; **retargeted** to live JavaCallout policy (`…/reference/policies/java-callout-policy`, HTTP 200) |
| [10] Kong Inc., "AI MCP Proxy plugin," `developer.konghq.com/plugins/ai-mcp-proxy/` | [10] Kong OSS 3.9.3 | [10] | **Replaced** in W2 with Kong Gateway OSS **3.9.3** |
| [11] Azure API Management MCP servers | [11] | [11] | Access date 2026-12-13 |
| [12] PostgREST Documentation v12 | [12] | [12] | URL unchanged; site redirected to v16 docs |
| [13] Portcullis v0.1.0 | [13] | [13] | Access date 2026-12-13 |
| [14] Hohpe and Woolf | [14] | [14] | Unchanged (no URL) |
| [15] JDBC API v4.3 | [15] | [15] | Unchanged (no URL) |
| [16] OWASP SQLi cheat sheet | [16] | [16] | Access date 2026-12-13 |
| [17] Hyde et al., Apache Calcite | [17] | [17] | Crossref authors (Begoli et al.); same DOI |
| [18] HikariCP | [18] | [18] | Access date 2026-12-13 |
| [19] Dhanaraj, Zenodo, concept `10.5281/zenodo.20174425` only | [19] | [19] | **v1.5.0 version DOI `10.5281/zenodo.25161940` primary**; concept secondary |
| [20] Apache APISIX (unversioned site) | [20] | [20] | **3.13.0** release URL |
| [21] Kong Gateway GitHub | [21] | [21] | Access date 2026-12-13; OSS version is [10] |
| [22] FastMCP (`jlowin/fastmcp`, unversioned) | [22] | [22] | **v2.14.7**; `PrefectHQ/fastmcp` |
| [23] k6 | [23] | [23] | Access date 2026-12-13 |
| [24] SSRN 6763918 | [24] | [24] | Access date 2026-12-13; HAL sibling **removed** in W2b |
| — | [25] HAL `hal-05622597` | **deleted** | **W2b:** no HAL deposit; W2 GET 200 was a bot wall; HAL API 0 docs. Not confirmed. Not a placeholder. |
| — | [26] developerz-ai/db-mcp-gateway v2.7.0 | [25] | T8 analogue; renumbered after HAL deletion |
| — | [27] dbread 0.10.0 | [26] | T8 analogue; renumbered |
| — | [28] safedb-mcp (narekmalk) v0.5.0 | [27] | T8 analogue; renumbered |
| — | [29] safedb-mcp (panhong2025) 1.0.0 | [28] | T8 analogue; renumbered |
| — | [30] Li et al., SIGOPS ATC 2026 | [29] | **Kept.** Traced to T8 YAML literature (not the comparison-table system rows). W2 opened Crossref + arXiv. Renumbered after HAL deletion. |

---

## Claim that [9] supported (Access CR; OSP not in repo)

The current OSP is not in this repository, so §1.2 of that document was
not edited here. In the **rejected** Access CR `.tex` (path above; do not
confuse with the OSP):

- `\subsection{Organisation}` is §1.2 and does **not** cite [9].
- [9] is used in **§II-A Background** for: "Major gateway platforms have
  added MCP proxy capabilities, allowing an OpenAPI-described backend to
  be exposed to agents as MCP tools [9], [10], [11]."
- Introduction §I (not §1.2) says a gateway "imports and exposes to
  agents through its own MCP proxy" without a [9] marker.
- §III describes **embedded mode on Apigee X as a Java Callout**.

W2b therefore did not keep the 404 MCP-proxy URL. The bibliographic slot
[9] now points at the live JavaCallout policy page, which is the Apigee
surface this repository actually implements (`docs/apigee/README.md`).
The II-A claim that Apigee documents a "Create an MCP proxy" product page
is **unsupported** by a live Google Cloud URL as of 2026-12-13 (GET 404
on `…/develop/mcp-proxy`; guessed blog URLs returned 404 HTML). If OSP
§1.2 (or II-A) still asserts that product page, drop or rewrite that
sentence; do not restore the 404.

---

## Unresolved URLs

Opened 2026-12-13 (W2) unless noted. Nothing was replaced with archive.org.

| URL | Result | Used in |
| --- | --- | --- |
| https://cloud.google.com/apigee/docs/api-platform/develop/mcp-proxy | HTTP 404 (redirects to `docs.cloud.google.com/.../mcp-proxy`, still 404). **Dropped in W2b; not cited.** | former W2 [9] |
| https://cloud.google.com/apigee/docs/api-platform/reference/policies/java-callout-policy | W2b GET HTTP 200 (redirects to `docs.cloud.google.com/.../java-callout-policy`) | [9] |
| https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6763918 and https://ssrn.com/abstract=6763918 | HTML HTTP 403. `https://doi.org/10.2139/ssrn.6763918` content negotiation (`application/citeproc+json`) succeeded | [24] |
| https://dl.acm.org/doi/10.1145/3183713.3190662 | HTML HTTP 403. Crossref `https://api.crossref.org/works/10.1145/3183713.3190662` HTTP 200 | [17] |
| https://dl.acm.org/doi/10.1145/3828523.3857007 | HTML HTTP 403. Crossref HTTP 200; https://arxiv.org/abs/2607.15593v2 HTTP 200 | [29] |
| https://hal.science/hal-05622597 | First HEAD 404; browser-UA GET HTTP 200 with bot-check HTML. HAL Solr API: 0 docs for this id. **Entry deleted in W2b; URL is not a citation.** | former W2 [25] |
| https://zenodo.org/records/25161940 (HTML GET, one client) | HTML 403 on a later GET; DOI HEAD `https://doi.org/10.5281/zenodo.25161940` HTTP 200 and Zenodo REST `https://zenodo.org/api/records/25161940` HTTP 200 (v1.5.0, concept `10.5281/zenodo.20174425`) | [19] |

---

## Remaining entries not successfully opened as full-text HTML during W2

W2 (PR #55) said every URL was opened with HTTP HEAD or GET on 2026-12-13.
There is no separate fetch-log file in the repository; this checklist uses
that PR body, the W2 notes in this file, and the unresolved table. Honest
status for **remaining** entries:

| W2b | Opened in W2? | Note |
| --- | --- | --- |
| [1]–[8], [10]–[13], [16], [18], [20]–[23], [25]–[28] | Yes, per W2 notes (GitHub/docs URLs; no unresolved row) | No fetch log to re-verify byte-for-byte |
| [9] | **No** (404 in W2) | Reopened in W2b at the JavaCallout policy URL (HTTP 200) |
| [14] Hohpe and Woolf | **No URL**; not fetched | Book citation only |
| [15] JDBC API v4.3 | **No URL**; not fetched | Specification citation only |
| [17] Calcite | ACM HTML **403**; Crossref metadata **200** | Full ACM page not opened |
| [19] Zenodo | DOI HEAD **200**, REST **200**; HTML **403** on a later GET | Record opened via DOI/API, not the HTML landing |
| [24] SSRN | HTML **403**; DOI citeproc **200** | Landing not opened |
| [29] Li et al. | ACM HTML **403**; Crossref **200**; arXiv abs **200** | Paper opened via arXiv/Crossref, not ACM HTML |
| former HAL | GET 200 bot wall; API 0 docs | **Deleted**; was not a successful open of a deposit |
