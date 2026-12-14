# Point-by-point response to reviewers — SOFTX-D-26-00994

Manuscript: GatewayDB-MCP (SoftwareX OSP resubmission)  
Software version discussed: **v1.5.0**  
Archive: version DOI **10.5281/zenodo.25161940** (primary); concept DOI **10.5281/zenodo.20174425** (secondary)

Manuscript conversion source: `docs/manuscript/GatewayDB-MCP-SoftwareX-OSP-v2.md` (markdown; not the PDF). Figures: Task F redraws at ~600 dpi.

Substitutions relative to the first-submission package: security figures are
**46 of 47** (not 41 of 47); the **trust boundary** (shared-secret refusal of
direct bridge callers) and the **audit boundary** (tool-level denials invisible
to gateway HTTP audit) are added to the change set.

---

## Reviewer 1

### R1.1 Adoption and community (§4.3) overstates traction

**Response.** §4.3 now leads with the absence of external adoption (no stars,
forks or watchers; no known deployment outside the project). The practitioner
sentence states that the review was **internal to the project**. Contributor-
infrastructure files are listed after that absence, as readiness signals rather
than adoption signals.

### R1.2 Citation metadata inconsistency (ICSA BibTeX / originality)

**Response.** The repository citation path for this article is the Zenodo
**v1.5.0** archive (version DOI primary). The cover letter no longer asserts a
HAL deposit. Any ICSA proceedings BibTeX leftover is treated as an error to be
kept clear of the submission package; this OSP is the journal submission under
consideration.

### R1.3 Zenodo DOI mismatch / placeholder

**Response.** Table 1 **C2** cites `github.com/open-gw/gateway-db-mcp/tree/v1.5.0`
with permanent archive **doi.org/10.5281/zenodo.25161940** (version DOI) and
concept DOI **10.5281/zenodo.20174425**. C1 is **v1.5.0**.

### R1.4 Security framing: two vs five layers

**Response.** Manuscript §2.2.2 and the repository security model use the same
five-layer numbering (mandatory floor; gateway authentication; discovery filter;
query validator; resource bounds).

### R1.5 OWASP suite scope / not a penetration test

**Response.** §2.2.2 states explicitly that the suite is a curated regression
corpus, not a penetration test, and makes no completeness claim against SQL
injection in general. Layer 4 blocks **46 of 47** payloads; the single residual
is documented with its containment boundary.

### R1.6–R1.10 Minor comments

**Response.** C5/C6 now describe optional driver profiles. Performance and
reproducibility are reported in §§3.2–4.2 with Kong and APISIX measurements.
The former hypothetical reproducibility scenario is replaced by a measured
two-gateway demonstration (§4.1). The generative-AI declaration is the verbatim
statement required for this revision. Preprint disclosure appears in Data
availability (SSRN only; HAL withdrawn).

---

## Reviewer 2

### R2.1 Security scope — allowedTables vs POST /query

**Response.** §2.2.2 states plainly that `allowedTables` is a discovery filter
and is **not** enforced against the SQL target in `POST /query`, with the
integrity vs confidentiality separation called out. Interim operator mitigation
(restrict DB grants) and the planned Calcite AST validator are described.

### R2.2 Regulated-enterprise claims too strong

**Response.** Abstract and framing no longer lean on unvalidated regulated-
enterprise deployment claims; confidentiality is not claimed as guaranteed for
arbitrary SQL.

### R2.3 Validation across platforms

**Response.** Table 4 distinguishes Kong OSS 3.9.3 and APISIX 3.13.0 (validated
end to end) from Apigee X (generator output only) and Azure API Management (not
attempted). Figure 1 matches that pair.

### R2.4 Evaluation limited — performance / reproducibility

**Response.** §§3.2 and 4.1–4.2 report conformance through two gateways,
manifest equivalence bounds, and policy/proxy latency decomposition. The
**trust boundary** cost is reported separately; published latency arms remain
those without the shared-secret check.

### R2.5 SQL injection results table

**Response.** Table 3 is regenerated from `results/security/owasp-run.csv` with
corpus labels verbatim and residual property-at-risk from
`residual-payloads.csv`. Totals: **47** cases, **46** blocked at Layer 4, **1**
residual (filesystem exposure under `LOAD_FILE`).

### R2.6 Comparison with related tools

**Response.** Table 5 compares GatewayDB-MCP with MCP Toolbox, FreePeak,
db-mcp-gateway, dbread and PostgREST from `docs/related-work/sources.yaml`.

### R2 minor comments

**Response.** MCP is defined at first use; defence-in-depth spelling is
consistent with the British form used in the manuscript; figures redrawn at
600 dpi; platform claims qualified; abstract security detail reduced relative
to the first submission’s denser framing where the revision text already moved
detail into §2.2.2.

**Audit boundary (added since first submission).** Conformance runs show that
when the query validator rejects a statement, both gateways still record a
successful HTTP transaction; tool-level denials must be captured at the tool
layer.

---

## Reviewer 3

### R3.1 Combination of existing technologies / contribution

**Response.** §1 and §2.1 state that the contribution is not inventing JDBC,
OpenAPI or MCP, but removing a certification surface by delegating governance,
with the cost measured (§4.2) and the boundaries reported (trust path; audit).

### R3.2 Multi-platform evaluation

**Response.** End-to-end validation is reported for Kong and APISIX (Table 4),
not only a single commercial gateway. Apigee X and Azure are not over-claimed.

### R3.3 Clear comparison with related MCP tools

**Response.** Addressed by Table 5 and the sourced characterisations in §1.2.

### R3.4 Reproducibility only explained by example

**Response.** §4.1 replaces the hypothetical with a measured demonstration: the
same declaration behind two gateways yields the same eight-tool manifest, with
explicit disagreement on error and telemetry behaviour.

### R3.5 Performance information

**Response.** Table 6 and Fig. 3 report proxy and policy deltas; concurrency
divergence is disclosed. **Trust-boundary** latency is reported as a separate
measurement with no stable cost established above harness noise for medians.

---

## Summary of figure/number substitutions for editors

| Topic | First submission | This revision |
| --- | --- | --- |
| Layer 4 OWASP | 41 of 47 (87%), six residuals | **46 of 47**, one residual |
| Trust boundary | not present | shared-secret refusal of direct callers |
| Audit boundary | not present | tool denials invisible to gateway HTTP audit |
| Validated gateways | Apigee-heavy narrative | Kong 3.9.3 + APISIX 3.13.0 end to end |
| Archive | concept/version confusion at v1.0.0 | v1.5.0 version DOI primary |
