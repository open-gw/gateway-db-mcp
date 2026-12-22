#!/usr/bin/env python3
"""Walk tagged releases v1.0.0..v1.5.0 and score each corpus with ScoreCorpus.

One-command W8 bisection. Disposable worktrees. Does not checkout tags over
the production working tree. Does not modify QueryValidator or the corpus.

Writes docs/paper3/faults/W8-bisection-rerun.log. Leaves the original
docs/paper3/faults/W8-bisection.log untouched.

Scorer: docs/paper3/scripts/ScoreCorpus.java (original recovered file).
"""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SCORER = Path(__file__).resolve().parent / "ScoreCorpus.java"
ORIGINAL_LOG = REPO / "docs" / "paper3" / "faults" / "W8-bisection.log"
RERUN_LOG = REPO / "docs" / "paper3" / "faults" / "W8-bisection-rerun.log"
HISTORY_CSV = REPO / "results" / "security" / "validator-version-history.csv"
QV_REL = "src/main/java/io/github/opengw/dbmcp/security/QueryValidator.java"
CORPUS_REL = "src/test/resources/owasp-sqli.txt"
TAGS = [
    "v1.0.0",
    "v1.0.1",
    "v1.0.2",
    "v1.1.0",
    "v1.2.0",
    "v1.3.0",
    "v1.4.0",
    "v1.5.0",
]


def die(msg: str) -> None:
    raise SystemExit(msg)


def run(
    args: list[str],
    *,
    cwd: Path | None = None,
    check: bool = True,
    capture: bool = True,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        check=check,
        text=True,
        capture_output=capture,
    )


def git(*args: str, cwd: Path | None = None) -> str:
    proc = run(["git", "-C", str(cwd or REPO), *args], check=False)
    if proc.returncode != 0:
        die(proc.stderr or proc.stdout or f"git {' '.join(args)} failed")
    return proc.stdout


def find_java() -> tuple[str, str]:
    candidates: list[Path] = []
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        candidates.append(Path(java_home))
    which_java = shutil.which("java")
    which_javac = shutil.which("javac")
    if which_java and which_javac:
        # Prefer a real JDK over the macOS stub at /usr/bin/java.
        java_path = Path(which_java).resolve()
        if java_path != Path("/usr/bin/java"):
            return str(Path(which_javac).resolve()), str(java_path)
    home_tool = Path("/usr/libexec/java_home")
    if home_tool.exists():
        proc = run([str(home_tool)], check=False)
        if proc.returncode == 0 and proc.stdout.strip():
            candidates.append(Path(proc.stdout.strip()))
    candidates.extend(
        [
            Path("/Library/Java/JavaVirtualMachines/jdk-22.jdk/Contents/Home"),
            Path("/opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home"),
            Path("/opt/homebrew/opt/openjdk"),
        ]
    )
    for home in candidates:
        javac = home / "bin" / "javac"
        java = home / "bin" / "java"
        if javac.is_file() and java.is_file():
            return str(javac), str(java)
    die("No JDK found. Set JAVA_HOME to a JDK that provides javac and java.")
    raise AssertionError("unreachable")


def scorer_commit_sha() -> str:
    sha = git("log", "-1", "--format=%H", "--", "docs/paper3/scripts/ScoreCorpus.java").strip()
    if not sha:
        die("ScoreCorpus.java is not committed; commit the scorer before re-running.")
    return sha


def payload_line_count(corpus_text: str) -> int:
    # Same count as the original log: non-empty lines whose first field is not a comment.
    n = 0
    for line in corpus_text.splitlines():
        if not line.strip():
            continue
        first = line.split()[0]
        if first.startswith("#"):
            continue
        n += 1
    return n


def bypass_payload_line_count(corpus_text: str) -> int:
    n = 0
    for line in corpus_text.splitlines():
        if not line.strip():
            continue
        first = line.split()[0]
        if first.startswith("#"):
            continue
        if "[BYPASS-L4]" in line:
            n += 1
    return n


def main() -> int:
    if not SCORER.is_file():
        die(f"missing scorer: {SCORER}")
    if ORIGINAL_LOG.resolve() == RERUN_LOG.resolve():
        die("refusing to overwrite the original W8-bisection.log")

    javac, java = find_java()
    scorer_sha = scorer_commit_sha()
    scorer_blob = git("rev-parse", f"HEAD:docs/paper3/scripts/ScoreCorpus.java").strip()
    host = f"{platform.system()} {platform.release()} {platform.machine()}"
    date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lines: list[str] = [
        "# W8 bisection re-run — parsed-payload Layer 4 counts per release tag",
        f"# Date: {date}",
        f"# Host: {host}",
        "# Method: disposable worktree; compile each tag's QueryValidator; strip [BYPASS-L4] from payload lines before QueryValidator.validate(payload, true)",
        "# Scorer source: docs/paper3/scripts/ScoreCorpus.java (ORIGINAL recovered file; scoring body unaltered)",
        f"# Scorer commit SHA: {scorer_sha}",
        f"# Scorer blob: {scorer_blob}",
        f"# Repo: {REPO}",
        "# Note: corpus_BYPASS_payload_lines counts non-comment lines carrying [BYPASS-L4], not comment mentions",
        "# Original log left in place: docs/paper3/faults/W8-bisection.log",
        "#",
        "",
    ]

    tmp = Path(tempfile.mkdtemp(prefix="w8-bisection-rerun-"))
    worktrees: list[Path] = []
    summary: list[str] = []
    try:
        for tag in TAGS:
            wt = tmp / f"wt-{tag}"
            add = run(
                ["git", "-C", str(REPO), "worktree", "add", "--detach", str(wt), tag],
                check=False,
            )
            if add.returncode != 0:
                die(add.stderr or add.stdout or f"worktree add failed for {tag}")
            worktrees.append(wt)

            sha = git("rev-parse", "HEAD", cwd=wt).strip()
            corpus_blob = git("rev-parse", f"HEAD:{CORPUS_REL}", cwd=wt).strip()
            qv_blob = git("rev-parse", f"HEAD:{QV_REL}", cwd=wt).strip()
            corpus_text = git("show", f"HEAD:{CORPUS_REL}", cwd=wt)
            qv_text = git("show", f"HEAD:{QV_REL}", cwd=wt)

            build = tmp / f"build-{tag}"
            qv_out = build / "io" / "github" / "opengw" / "dbmcp" / "security"
            qv_out.mkdir(parents=True, exist_ok=True)
            (qv_out / "QueryValidator.java").write_text(qv_text)
            (build / "owasp-sqli.txt").write_text(corpus_text)
            shutil.copy2(SCORER, build / "ScoreCorpus.java")

            compile_qv = run(
                [javac, "io/github/opengw/dbmcp/security/QueryValidator.java"],
                cwd=build,
                check=False,
            )
            compile_scorer = run(
                [javac, "-cp", ".", "ScoreCorpus.java"],
                cwd=build,
                check=False,
            )
            score = run(
                [java, "-cp", ".", "ScoreCorpus", "owasp-sqli.txt"],
                cwd=build,
                check=False,
            )
            if compile_qv.returncode != 0 or compile_scorer.returncode != 0 or score.returncode != 0:
                detail = "\n".join(
                    [
                        compile_qv.stdout,
                        compile_qv.stderr,
                        compile_scorer.stdout,
                        compile_scorer.stderr,
                        score.stdout,
                        score.stderr,
                    ]
                )
                die(f"compile/run failed for {tag}:\n{detail}")
            score_line = score.stdout.strip()
            if not score_line.startswith("total="):
                die(f"unexpected scorer output for {tag}: {score.stdout!r}")

            lines.extend(
                [
                    f"===== TAG {tag} =====",
                    f"command: git worktree add --detach <worktree> {tag}",
                    (add.stdout + add.stderr).rstrip("\n"),
                    f"commit: {sha}",
                    f"corpus_blob: {corpus_blob}",
                    f"QueryValidator_blob: {qv_blob}",
                    f"corpus_payload_lines: {payload_line_count(corpus_text)}",
                    f"corpus_BYPASS_payload_lines: {bypass_payload_line_count(corpus_text)}",
                    "command: javac io/github/opengw/dbmcp/security/QueryValidator.java && javac -cp . ScoreCorpus.java && java -cp . ScoreCorpus owasp-sqli.txt",
                    score_line,
                    "",
                ]
            )
            summary.append(f"{tag}: {score_line}")

            git("worktree", "remove", "--force", str(wt))
            worktrees.remove(wt)

        lines.append("===== SUMMARY (tag -> figure) =====")
        lines.extend(summary)
        lines.append("")
        lines.append("===== CROSS-CHECK vs committed results/security/validator-version-history.csv =====")
        lines.append(HISTORY_CSV.read_text().rstrip("\n"))
        lines.append("")
        lines.append("===== NARRATIVE CHECK (observed) =====")
        blocked_41 = [row for row in summary if "blocked=41" in row]
        if blocked_41:
            lines.append("Tags yielding blocked=41: " + "; ".join(blocked_41))
        else:
            lines.append("No tag in this re-run yields blocked=41.")
        lines.append("")
    finally:
        for wt in list(worktrees):
            run(
                ["git", "-C", str(REPO), "worktree", "remove", "--force", str(wt)],
                check=False,
            )
        shutil.rmtree(tmp, ignore_errors=True)

    RERUN_LOG.write_text("\n".join(lines) + "\n")
    sys.stdout.write(RERUN_LOG.read_text())
    print(f"WROTE {RERUN_LOG}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
