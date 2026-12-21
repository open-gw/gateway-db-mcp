# W5 — Manifest identity claimed without a control arm

| Field | Content |
| --- | --- |
| Symptom | Identical eight-tool manifests behind Kong and APISIX were reported as gateway-agreement / substitutability evidence. A no-gateway FastMCP capture is the same — the converter produces the manifest; gateways only proxy. |
| Exhibiting artifact | **Uncontrolled claim (manuscript):** SoftX OSP abstract — “The same unmodified configuration behind Kong Gateway 3.9 and Apache APISIX 3.13 produces identical eight-tool manifests…” (`docs/manuscript/submission/manuscript-osp.md`). Parallel claims flagged in `docs/manuscript/task-v-verdict.md` (V3) for §1.1, §3.2, §4.1, §5. **Control capture (Task V3):** `results/conformance/manifest-comparison/` — `fastmcp-direct.json`, `kong.json`, `apisix.json`, `README.md`. Captured **2026-12-14T02:50:11Z**, FastMCP 2.14.7. Canonical tools JSON SHA-256 identical across all three: `e794d801a420f2e98d0fa12f29e664f5e0406310dfdc216875ade844aad71e66`. Verdict: identity **established**; **not** a gateway-differentiation finding (one FastMCP upstream). |
| Published reach | SoftX OSP **revision** abstract / conclusions still lead with identical eight-tool manifests (`manuscript-osp.md`). SoftX first submission asserted gateway substitutability without the measured two-gateway test (manuscript §1 notes “submitted version asserted…”). SSRN companion describes earlier release (not re-fetched here). Zenodo archive includes conformance trees when deposited with the repo. |
| Detection route | control arm (fastmcp-direct vs kong vs apisix) |
| Corrected value | Three-way equality under one FastMCP; demote gateway-agreement reading. Control established in PR #63 / commit landing `results/conformance/manifest-comparison/` (`b03c8ef` lineage / V3). Correct comparative evidence remains denial/telemetry **divergences** in `results/conformance/comparison.md`. |
| Reader-detectability | **No** from SoftX abstract alone (presents identity as gateway result). **Yes** once the archive includes `manifest-comparison/README.md` and `fastmcp-direct.json` — a reader comparing digests sees the control. Prior conformance-only Kong/APISIX pair without fastmcp-direct would **not** reveal the confound. |
| Correction status | Control artifacts committed. Manuscript body **still carries** the uncontrolled abstract claim (Task V author cuts listed; this Task W does not edit SoftX body). |

## Versions / texts whose abstract led with the uncontrolled claim

| Text | Identifier | Observation |
| --- | --- | --- |
| SoftX OSP revision markdown | `docs/manuscript/submission/manuscript-osp.md` | Abstract still pairs “identical eight-tool manifests” with gateway names |
| SoftX OSP v2 working copy | `docs/manuscript/GatewayDB-MCP-SoftwareX-OSP-v2.md` | Same |
| SoftX first submission | SOFTX-D-26-00994 (body not in repo) | Cover/point-by-point imply stronger substitutability narrative before measured §4.1 |
