# W7 — Residual payload attributed to the wrong control

| Field | Content |
| --- | --- |
| Symptom | Single Layer 4 residual `SELECT LOAD_FILE('/etc/passwd')` attributed to engine `secure_file_priv` alone. Emptying `secure_file_priv` still yields NULL for `readonly_user` → binding control is missing **FILE** privilege / Layer 1. **This fault understates the system’s own result** (a counterexample that strengthens Layer 1, mis-credited to a second control). |
| Exhibiting artifact | **Both runs recorded in** `results/security/load-file-containment.md` (Task V2; date observed **2026-12-14**; image `mysql:8.0` / 8.0.46). **Phase A** (shipped default `secure_file_priv=/var/lib/mysql-files/`): readonly_user LOAD_FILE → NULL. **Phase B** (`mysqld --secure-file-priv=`, empty): readonly_user LOAD_FILE('/etc/passwd') → **still NULL**; root → non-NULL. **Phase C** (FILE granted + empty priv): readonly_user → non-NULL. Grants pattern: USAGE+SELECT only (`sidecar/grants/mysql-8.0.sql` aligned). Residual CSV: `results/security/residual-payloads.csv`. |
| Published reach | SoftX OSP revision Table 3 / §2.2.2 prose naming `secure_file_priv` and “an operator who relaxes `secure_file_priv` loses it” (`manuscript-osp.md` — V2 flags these sentences). SoftX first submission (per revision language “earlier versions… recorded as residual” and residual containment wording). Zenodo v1.5.0 description still mentions `secure_file_priv` **and** absence of FILE (partially corrected). Abstract/conclusions residual containment “by database engine configuration” without naming FILE — incomplete. |
| Detection route | control arm (Phase B empty `secure_file_priv`) |
| Corrected value | Missing FILE is **sufficient** for NULL under emptied `secure_file_priv`; reference deployment uses **both** FILE revoke and default `secure_file_priv`. Fig. 2 camera-ready (`make_fig2.py` / `Fig2-v4.png`) states `secure_file_priv` is a second, independent control. Record: `load-file-containment.md`; PR #62 / `1d01691`. |
| Reader-detectability | **No** from SoftX prose that only names `secure_file_priv`. **Yes** with archive file `results/security/load-file-containment.md` (Phases A–C). A reader who only emptied `secure_file_priv` in their own lab would detect it; inspection of the paper alone would not. |
| Correction status | Experiment committed. Fig. 2 updated toward Layer 1 containment. Manuscript residual sentences still partially wrong/incomplete per V2 cut list (`task-v-verdict.md`). Zenodo v1.5.0 description improved (names FILE absence). |

## Counterexample note

Mis-attribution **understates** GatewayDB-MCP’s Layer 1 contribution: the residual remains contained for the read-only user even when the control the paper blamed is removed. Recording W7 as an instrumentation/attribution fault, not as a security hole in Layer 1.
