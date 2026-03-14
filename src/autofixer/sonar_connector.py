"""Simple Sonar connector for loading findings and normalizing them.

Prototype behavior: parse exported JSON from Sonar and convert to normalized autofixer findings.
"""
from typing import Any, Dict, List, Optional


def load_sonar_report(path: str) -> Dict[str, Any]:
    import json

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_sonar_issue(issue: Dict[str, Any]) -> Dict[str, Any]:
    # Minimal normalizer. Extend mapping as needed.
    metadata: Dict[str, Any] = {}
    file_path = issue.get("component", "")
    if "/" in file_path:
        # Sonar component includes project key and file path, take suffix after ':'
        file_path = file_path.split(":")[-1]
    rule = issue.get("rule", "sonar-issue")
    severity = issue.get("severity")
    text = issue.get("message")
    if issue.get("type"):
        metadata["sonar_type"] = issue["type"]
    return {
        "finding_id": issue.get("key") or issue.get("id") or "sonar-unknown",
        "source": "sonar",
        "rule": rule,
        "path": file_path,
        "line": issue.get("line"),
        "severity": severity,
        "message": text,
        "metadata": metadata,
    }


def get_findings_from_sonar_report(report: Dict[str, Any]) -> List[Dict[str, Any]]:
    # Sonar exports may include issues directly under 'issues'.
    issues = report.get("issues")
    if not issues:
        return []
    return [normalize_sonar_issue(issue) for issue in issues]


def find_top_issue(report: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    findings = get_findings_from_sonar_report(report)
    return findings[0] if findings else None
