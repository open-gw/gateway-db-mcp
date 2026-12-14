# Cover letter — SoftwareX OSP resubmission (SOFTX-D-26-00994)

Dear SoftwareX Editorial Team,

I resubmit for your consideration the Original Software Publication (OSP) titled
**GatewayDB-MCP: A Configuration-Driven Bridge from JDBC Databases to MCP Tool
Endpoints in Enterprise API Gateways** (manuscript number SOFTX-D-26-00994).

## What the software does

GatewayDB-MCP bridges a JDBC-compatible relational database to an API gateway's
MCP surface through property configuration alone, without custom application
code. Authentication, rate limiting and audit are delegated to policies the
gateway already runs. The software is open-source (Apache 2.0), tagged **v1.5.0**,
and permanently archived at Zenodo:

- **Version DOI (primary):** https://doi.org/10.5281/zenodo.25161940
- **Concept DOI (secondary):** https://doi.org/10.5281/zenodo.20174425

Repository: https://github.com/open-gw/gateway-db-mcp

## What changed since the first submission (high level)

- Security reporting corrected to **46 of 47** Layer 4 blocks (was 41 of 47);
  the single residual is a file-read function contained by engine configuration
  (`secure_file_priv`), with Table 3 regenerated from committed artifacts.
- **Trust boundary:** the bridge now refuses direct callers unless a shared
  secret is presented (gateway-to-bridge path); latency figures remain those
  measured on a path without that check, stated explicitly in §4.2.
- **Audit boundary:** MCP tool errors return inside successful HTTP
  transactions, so gateway audit does not observe tool-level denials (measured
  on Kong and APISIX conformance runs).
- End-to-end validation is reported for **Kong Gateway OSS 3.9.3** and
  **Apache APISIX 3.13.0**; Apigee X is generator-output only; Azure API
  Management is not claimed as exercised.
- Code metadata Table 1: **C1 v1.5.0**; **C2** points at the v1.5.0 tree with
  the version DOI primary and concept DOI secondary; **C5/C6** state database
  drivers as optional Maven profiles.

A detailed point-by-point response to Reviewers 1–3 accompanies this letter.

## Prior publications — disclosure

1. SSRN preprint (Abstract ID 6763918, DOI: 10.2139/ssrn.6763918). Posted in
   accordance with Elsevier's preprint policy. Describes an earlier release;
   revised in December 2026 to withdraw superseded security figures.
2. **No HAL deposit** is cited. An earlier cover letter mentioned HAL
   (hal-05622597); that claim is withdrawn and must not be repeated.

This OSP has not been published elsewhere. Any BibTeX/README leftovers that once
pointed at a non-existent IEEE ICSA 2026 proceedings entry have been corrected
in the repository in favour of the Zenodo archive citation.

## Template and length

The manuscript follows the SoftwareX article template **Version 6 (March 2026)**
structure (Motivation and significance; Software description; Illustrative
examples; Impact; Conclusions; metadata Table 1). Live re-fetch of the Guide for
Authors was blocked in the build environment (HTTPS 403); the author should
confirm on Elsevier's Guide for Authors that Version 6 remains current before
upload. Content for this conversion was taken from the author markdown
`GatewayDB-MCP-SoftwareX-OSP-v2.md` (not the PDF). Length versus the 4,000-word
OSP limit is reported in `docs/manuscript/submission/length-report.md` (over
limit; not cut in this pass).

Thank you for considering this resubmission.

Sincerely,

Rinu Dhanaraj  
Independent Researcher, Alpharetta, GA, USA  
hello@open-gw.com  
ORCID: 0009-0007-9082-8846  
GitHub: https://github.com/open-gw
