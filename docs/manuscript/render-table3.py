#!/usr/bin/env python3
"""Generate docs/manuscript/table3-payload-outcomes.md from artifacts.

Reads:
  results/security/owasp-run.csv
  results/security/residual-payloads.csv
  src/test/resources/owasp-sqli.txt  (category labels verbatim)

Does not edit those files. Stop if totals are not 47 cases / 46 blocked.

    python3 docs/manuscript/render-table3.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "src" / "test" / "resources" / "owasp-sqli.txt"
OWASP_RUN = ROOT / "results" / "security" / "owasp-run.csv"
RESIDUAL = ROOT / "results" / "security" / "residual-payloads.csv"
OUTPUT = Path(__file__).resolve().parent / "table3-payload-outcomes.md"

EXPECTED_CASES = 47
EXPECTED_BLOCKED = 46
MARKER = "[BYPASS-L4]"
LABEL_RE = re.compile(r"^#\s*──\s*(.+?)\s*─+\s*$")


def fail(message: str) -> None:
    sys.exit(message)


def load_run() -> dict[int, dict]:
    rows: dict[int, dict] = {}
    with OWASP_RUN.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pid = int(row["payload_id"])
            rows[pid] = row
    return rows


def load_residual_properties() -> dict[str, str]:
    props: dict[str, str] = {}
    with RESIDUAL.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            payload = (row.get("payload") or "").strip()
            threatened = (row.get("property_threatened") or "").strip()
            if payload:
                props[payload] = threatened
    return props


def parse_corpus() -> list[dict]:
    """Return payload rows with verbatim section labels from the corpus."""
    sections: list[dict] = []
    current_label: str | None = None
    payloads: list[str] = []

    def flush() -> None:
        nonlocal current_label, payloads
        if current_label is None:
            return
        sections.append({"label": current_label, "payloads": payloads})
        payloads = []

    for raw in CORPUS.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip("\n")
        match = LABEL_RE.match(line)
        if match:
            flush()
            current_label = match.group(1).strip()
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if current_label is None:
            fail(f"payload before any category label: {stripped!r}")
        payload = stripped
        if MARKER in payload:
            payload = payload.split(MARKER, 1)[0].rstrip()
        payloads.append(payload)
    flush()
    if not sections:
        fail("no category labels found in corpus")
    return sections


def cell(value: str) -> str:
    return value.replace("|", "\\|")


def main() -> None:
    run = load_run()
    residual_props = load_residual_properties()
    sections = parse_corpus()

    payload_id = 0
    body_rows: list[tuple[str, int, int, int, str]] = []
    total_cases = 0
    total_blocked = 0
    total_residual = 0

    for section in sections:
        cases = 0
        blocked = 0
        residual = 0
        properties: list[str] = []
        for payload in section["payloads"]:
            payload_id += 1
            row = run.get(payload_id)
            if row is None:
                fail(f"owasp-run.csv missing payload_id={payload_id}")
            outcome = (row.get("observed_outcome") or "").strip()
            cases += 1
            if outcome == "blocked":
                blocked += 1
            elif outcome == "passed":
                residual += 1
                prop = residual_props.get(payload, "")
                if prop:
                    properties.append(prop)
            else:
                fail(
                    f"payload_id={payload_id} has unexpected outcome {outcome!r}"
                )
        total_cases += cases
        total_blocked += blocked
        total_residual += residual
        if residual == 0:
            prop_cell = "n/a"
        else:
            unique = []
            for item in properties:
                if item not in unique:
                    unique.append(item)
            prop_cell = ", ".join(unique) if unique else ""
        body_rows.append(
            (section["label"], cases, blocked, residual, prop_cell)
        )

    if payload_id != len(run):
        fail(
            f"corpus payloads={payload_id} vs owasp-run.csv rows={len(run)}"
        )
    if total_cases != EXPECTED_CASES or total_blocked != EXPECTED_BLOCKED:
        fail(
            "STOP: totals do not reconcile to 47 cases / 46 blocked "
            f"(got cases={total_cases} blocked={total_blocked} "
            f"residual={total_residual}). Not grouping further."
        )
    if total_residual != EXPECTED_CASES - EXPECTED_BLOCKED:
        fail(
            f"STOP: residual={total_residual} does not match "
            f"{EXPECTED_CASES - EXPECTED_BLOCKED}"
        )

    lines = [
        "# Table 3 — payload outcomes by corpus label",
        "",
        "Generated from [`results/security/owasp-run.csv`](../../results/security/owasp-run.csv)",
        "and [`results/security/residual-payloads.csv`](../../results/security/residual-payloads.csv)",
        "with category labels taken verbatim from",
        "[`src/test/resources/owasp-sqli.txt`](../../src/test/resources/owasp-sqli.txt).",
        "Do not edit this file by hand. Re-run:",
        "",
        "```",
        "python3 docs/manuscript/render-table3.py",
        "```",
        "",
        "| label | cases | blocked at L4 | residual | property at risk (residual) |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for label, cases, blocked, residual, prop in body_rows:
        lines.append(
            f"| {cell(label)} | {cases} | {blocked} | {residual} | {cell(prop)} |"
        )
    lines.append(
        f"| **Total** | **{total_cases}** | **{total_blocked}** | "
        f"**{total_residual}** | |"
    )
    lines.append("")
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    print(
        f"wrote {OUTPUT.relative_to(ROOT)} "
        f"({total_cases} cases, {total_blocked} blocked, {total_residual} residual)"
    )


if __name__ == "__main__":
    main()
