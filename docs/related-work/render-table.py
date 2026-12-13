#!/usr/bin/env python3
"""Generate docs/related-work/comparison.md from sources.yaml.

The manuscript table is this script's output. Edit sources.yaml, then run:

    python3 docs/related-work/render-table.py

Requires PyYAML.
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required to render the table: python3 -m pip install pyyaml")

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "sources.yaml"
OUTPUT = ROOT / "comparison.md"
FORBIDDEN = "not documented"


def load() -> dict:
    data = yaml.safe_load(SOURCE.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        sys.exit("sources.yaml must be a mapping")
    return data


def require(condition: bool, message: str) -> None:
    if not condition:
        sys.exit(message)


def cell_evidence(cell: dict) -> list:
    evidence = cell.get("evidence") or []
    require(isinstance(evidence, list), "evidence must be a list")
    return evidence


def validate(data: dict) -> None:
    require(data.get("inspection_date") == "2026-12-13", "inspection_date must be 2026-12-13")
    columns = data.get("columns") or []
    require(columns, "columns must be non-empty")
    column_ids = []
    for column in columns:
        require(column.get("id") and column.get("label"), "each column needs id and label")
        column_ids.append(column["id"])
    systems = data.get("systems") or []
    require(systems, "systems must be non-empty")
    included = 0
    for system in systems:
        name = system.get("project") or "<unnamed>"
        for field in ("project", "repository", "documentation"):
            require(system.get(field), f"{name} is missing {field}")
        inspected = system.get("inspected") or {}
        require(inspected.get("commit"), f"{name} is missing inspected.commit")
        require(inspected.get("date") == "2026-12-13", f"{name} inspected.date must be 2026-12-13")
        if system.get("include") is False:
            require(system.get("omit_reason"), f"{name} is omitted without omit_reason")
            continue
        included += 1
        cells = system.get("cells") or {}
        for column_id in column_ids:
            require(column_id in cells, f"{name} has no cell {column_id}")
            cell = cells[column_id]
            value = str(cell.get("value") or "").strip()
            require(value, f"{name}.{column_id} has an empty value")
            require(FORBIDDEN not in value.lower(), f"{name}.{column_id} still says {FORBIDDEN!r}")
            evidence = cell_evidence(cell)
            if value == "not established":
                continue
            require(evidence, f"{name}.{column_id} has a value without a quotation")
            for item in evidence:
                quotation = str(item.get("quotation") or "").strip()
                url = str(item.get("url") or "").strip()
                require(quotation, f"{name}.{column_id} has an empty quotation")
                require(url.startswith("https://"), f"{name}.{column_id} quotation has no https URL")
                require(FORBIDDEN not in quotation.lower(), f"{name}.{column_id} quotation says {FORBIDDEN!r}")
            if system.get("id") == "mcp-toolbox" and "conformance" in value.lower():
                quoted = " ".join(str(item.get("quotation") or "") for item in evidence).lower()
                require(
                    "conformance" in quoted,
                    "MCP Toolbox cell claims conformance but no quotation says it",
                )
    require(included, "no system was included")
    literature = data.get("literature") or []
    require(literature, "literature searches must be recorded")
    for entry in literature:
        require(str(entry.get("finding") or "").strip(), "a literature entry has no finding")
        require(str(entry.get("url") or "").startswith("https://"), "a literature entry has no https URL")


def md_cell(text: str) -> str:
    collapsed = " ".join(str(text).split())
    return collapsed.replace("|", "\\|")


def evidence_blocks(cell: dict) -> list[str]:
    blocks = []
    for item in cell_evidence(cell):
        quotation = str(item.get("quotation") or "").strip()
        url = str(item.get("url") or "").strip()
        if not quotation:
            continue
        quoted = "\n".join("> " + line if line else ">" for line in quotation.splitlines())
        blocks.append(f"{quoted}\n>\n> Source: {url}")
    note = str(cell.get("inspection_note") or "").strip()
    if note:
        blocks.append(note)
    return blocks


def render(data: dict) -> str:
    columns = data["columns"]
    included = [system for system in data["systems"] if system.get("include") is not False]
    omitted = [system for system in data["systems"] if system.get("include") is False]
    headers = ["Feature"] + [system["project"] for system in included]
    lines = [
        "# Related-work comparison",
        "",
        "Generated from [`sources.yaml`](sources.yaml) by [`render-table.py`](render-table.py).",
        "Do not edit this file by hand. Re-run the script after changing the YAML.",
        "",
        f"Inspection date: {data['inspection_date']}.",
        "",
        data.get("method", "").strip(),
        "",
        "## Comparison",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for column in columns:
        row = [column["label"]]
        for system in included:
            row.append(system["cells"][column["id"]]["value"])
        lines.append("| " + " | ".join(md_cell(item) for item in row) + " |")

    lines.extend(["", "## Evidence", ""])
    for system in included:
        inspected = system["inspected"]
        release = inspected.get("release") or "no release tag inspected"
        lines.append(f"### {system['project']}")
        lines.append("")
        lines.append(f"- Repository: {system['repository']}")
        lines.append(f"- Documentation: {system['documentation']}")
        lines.append(f"- Inspected: {release}, commit `{inspected['commit']}`, {inspected['date']}")
        if system.get("why_included"):
            lines.append(f"- Why this row is included: {system['why_included'].strip()}")
        if system.get("notes"):
            lines.append(f"- Note: {system['notes'].strip()}")
        lines.append("")
        for column in columns:
            cell = system["cells"][column["id"]]
            lines.append(f"#### {column['label']}")
            lines.append("")
            lines.append(f"Cell: {cell['value'].strip()}")
            lines.append("")
            blocks = evidence_blocks(cell)
            if blocks:
                lines.extend(blocks)
                lines.append("")
            elif str(cell.get("value")).strip() == "not established":
                lines.append("No supporting quotation was found in the sources fetched for this cell.")
                lines.append("")

    lines.extend(["## Systems assessed and not given a row", ""])
    if omitted:
        for system in omitted:
            lines.append(f"- **{system['project']}** ({system['repository']}): {system['omit_reason'].strip()}")
    else:
        lines.append("None. Each assessed system met the inclusion test and has a row.")
    lines.append("")

    lines.extend(["## Overhead literature checked on the inspection date", ""])
    lines.append(data.get("overhead_claim", "").strip())
    lines.append("")
    for entry in data["literature"]:
        lines.append(f"### {entry['title']}")
        lines.append("")
        lines.append(entry["finding"].strip())
        lines.append("")
        lines.append(f"Source: {entry['url']}")
        lines.append("")
        for item in entry.get("evidence") or []:
            quotation = str(item.get("quotation") or "").strip()
            url = str(item.get("url") or "").strip()
            if not quotation:
                continue
            quoted = "\n".join("> " + line if line else ">" for line in quotation.splitlines())
            lines.append(quoted)
            lines.append(">")
            lines.append(f"> Source: {url}")
            lines.append("")

    lines.extend(["## Cells whose value changed", ""])
    lines.append(
        "The prior wording below is the characterisation named for the SoftwareX manuscript. "
        "It is not a quotation fetched from a manuscript file; this repository has no comparison table to diff."
    )
    lines.append("")
    for change in data.get("changed_cells") or []:
        lines.append(f"### {change['cell']}")
        lines.append("")
        lines.append(f"Prior characterisation: {change['prior'].strip()}")
        lines.append("")
        lines.append(f"Value now: {change['now'].strip()}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    data = load()
    validate(data)
    OUTPUT.write_text(render(data), encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(ROOT.parent.parent)}")


if __name__ == "__main__":
    main()
