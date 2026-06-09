#!/usr/bin/env python3
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
from pathlib import Path


def discover(specification: str) -> list[Path]:
    files: set[Path] = set()
    entries = [line.strip() for line in specification.splitlines() if line.strip()]
    for entry in entries or ["."]:
        path = Path(entry)
        if path.is_dir():
            files.update(item for item in path.rglob("*.docx") if item.is_file())
        elif path.is_file() and path.suffix.lower() == ".docx":
            files.add(path)
        else:
            files.update(
                Path(match)
                for match in glob.glob(entry, recursive=True)
                if Path(match).is_file() and Path(match).suffix.lower() == ".docx"
            )
    return sorted(files, key=lambda item: str(item))


def check(path: Path, config: str) -> tuple[dict[str, object], int]:
    command = [sys.executable, "-m", "han_docx_lint", str(path), "--format", "json"]
    if config:
        command.extend(["--config", config])
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        payload = {
            "file": str(path),
            "findings": [
                {
                    "rule": "runner-error",
                    "severity": "error",
                    "message": result.stderr.strip() or "han-docx-lint returned invalid JSON",
                }
            ],
        }
        return payload, 2
    return payload, result.returncode


def output(name: str, value: object) -> None:
    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with Path(github_output).open("a", encoding="utf-8") as stream:
            stream.write(f"{name}={value}\n")


def annotate(report: dict[str, object]) -> None:
    file = str(report.get("file", ""))
    for finding in report.get("findings", []):
        if not isinstance(finding, dict):
            continue
        severity = finding.get("severity")
        command = "error" if severity == "error" else "warning"
        if severity not in {"error", "warning"}:
            continue
        title = str(finding.get("rule", "han-docx-lint"))
        part = finding.get("part")
        paragraph = finding.get("paragraph")
        location = " ".join(
            value
            for value in (
                str(part) if part else "",
                f"paragraph {paragraph}" if paragraph else "",
            )
            if value
        )
        message = str(finding.get("message", "Finding"))
        if location:
            message = f"{message} ({location})"
        safe_message = message.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::{command} file={file},title={title}::{safe_message}")


def write_summary(payload: dict[str, object]) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return
    summary = payload["summary"]
    lines = [
        "## Han DOCX Lint",
        "",
        "| Files | Findings | Errors | Warnings |",
        "| ---: | ---: | ---: | ---: |",
        f"| {summary['files']} | {summary['findings']} | {summary['errors']} | {summary['warnings']} |",
        "",
    ]
    Path(summary_path).write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    files = discover(os.environ.get("INPUT_PATHS", "."))
    config = os.environ.get("INPUT_CONFIG", "")
    report_path = Path(os.environ.get("INPUT_REPORT", "han-docx-report.json"))
    fail_on_empty = os.environ.get("INPUT_FAIL_ON_EMPTY", "false").lower() == "true"
    reports: list[dict[str, object]] = []
    exit_code = 0

    for path in files:
        report, status = check(path, config)
        reports.append(report)
        annotate(report)
        exit_code = max(exit_code, status)

    findings = [
        finding
        for report in reports
        for finding in report.get("findings", [])
        if isinstance(finding, dict)
    ]
    errors = sum(item.get("severity") == "error" for item in findings)
    warnings = sum(item.get("severity") == "warning" for item in findings)
    payload = {
        "summary": {
            "files": len(files),
            "findings": len(findings),
            "errors": errors,
            "warnings": warnings,
        },
        "reports": reports,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    write_summary(payload)

    print(
        f"Checked {len(files)} DOCX file(s): "
        f"{errors} error(s), {warnings} warning(s), {len(findings)} total finding(s)."
    )
    output("report", report_path)
    output("files", len(files))
    output("errors", errors)
    output("warnings", warnings)
    if not files:
        print("::warning title=han-docx-action::No DOCX files matched the configured paths.")
        if fail_on_empty:
            return 1
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
