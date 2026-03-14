#!/usr/bin/env python3
"""Enterprise-grade CLI for Autonomous Auto Fixer.

Supports structured logging, secure secret management, AST-aware patching,
and containerized verification.
"""
import argparse
import json
import os
import sys
from typing import Dict, Optional

import structlog

from . import rules
from . import sonar_connector
from . import vcs_connector
from . import sandbox_runner
from . import llm_patch_generator
from . import secrets

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()


def _resolve_repo_path(repo_root: str, file_path: str) -> str:
    normalized = os.path.normpath(file_path)
    if normalized.startswith(repo_root):
        normalized = normalized[len(repo_root) :].lstrip(os.sep)
    return os.path.normpath(os.path.join(repo_root, normalized))


def process_finding(finding: Dict, repo_root: str = ".", use_llm: bool = False) -> str:
    path = finding.get("path")
    rule = finding.get("rule")
    finding_id = finding.get("finding_id", "unknown")
    
    log = logger.bind(finding_id=finding_id, rule=rule, path=path)

    if not path or not rule:
        log.error("invalid_finding_format")
        return ""

    file_path = _resolve_repo_path(repo_root, path)
    if not os.path.isfile(file_path):
        log.error("file_not_found", resolved_path=file_path)
        return f"# file not found: {file_path}\n"

    log.info("generating_patch", use_llm=use_llm)

    if use_llm:
        new_content = llm_patch_generator.get_llm_patch_for_file(finding, file_path)
        if new_content is None:
            log.error("llm_patch_failed")
            return f"# failed to generate LLM patch\n"
        import difflib
        with open(file_path, "r", encoding="utf-8") as f:
            old = f.readlines()
        new = new_content.splitlines(keepends=True)
        return "".join(difflib.unified_diff(old, new, fromfile=file_path, tofile=file_path))

    try:
        if rule == "unused-import":
            import_name = finding.get("metadata", {}).get("import_name")
            if not import_name:
                return "# missing import_name metadata\n"
            return rules.remove_unused_import(file_path, import_name)

        if rule == "bare-except":
            return rules.replace_bare_except(file_path)

        if rule == "dependency-vulnerability":
            pkg = finding.get("metadata", {}).get("package")
            ver = finding.get("metadata", {}).get("fixed_version")
            manifest = finding.get("metadata", {}).get("manifest_path", "requirements.txt")
            manifest_path = os.path.join(repo_root, manifest)
            if not pkg or not ver:
                return "# missing package or fixed_version metadata\n"
            return rules.bump_requirement_version(manifest_path, pkg, ver)

        if rule == "trivy-base-image":
            image = finding.get("metadata", {}).get("image_name")
            tag = finding.get("metadata", {}).get("new_tag")
            dockerfile = finding.get("metadata", {}).get("dockerfile_path", "Dockerfile")
            dockerfile_path = os.path.join(repo_root, dockerfile)
            if not image or not tag:
                return "# missing image_name or new_tag metadata\n"
            return rules.bump_docker_base_image(dockerfile_path, image, tag)
    except Exception as e:
        log.error("patch_generation_error", error=str(e))
        return f"# error during patch generation: {str(e)}\n"

    return "# rule not supported\n"


def apply_patch(repo_root: str, finding: Dict, use_llm: bool = False) -> Optional[str]:
    path = finding.get("path")
    rule = finding.get("rule")
    file_path = _resolve_repo_path(repo_root, path)
    
    log = logger.bind(finding_id=finding.get("finding_id"), rule=rule, path=file_path)

    try:
        new_content = None
        if use_llm:
            new_content = llm_patch_generator.get_llm_patch_for_file(finding, file_path)
        elif rule == "unused-import":
            import_name = finding.get("metadata", {}).get("import_name")
            if import_name:
                new_content = rules.remove_unused_import_content(file_path, import_name)
        elif rule == "bare-except":
            new_content = rules.replace_bare_except_content(file_path)
        elif rule == "dependency-vulnerability":
            pkg = finding.get("metadata", {}).get("package")
            ver = finding.get("metadata", {}).get("fixed_version")
            manifest = finding.get("metadata", {}).get("manifest_path", "requirements.txt")
            manifest_path = os.path.join(repo_root, manifest)
            if pkg and ver:
                new_content = rules.bump_requirement_version_content(manifest_path, pkg, ver)
                file_path = manifest_path
        elif rule == "trivy-base-image":
            image = finding.get("metadata", {}).get("image_name")
            tag = finding.get("metadata", {}).get("new_tag")
            dockerfile = finding.get("metadata", {}).get("dockerfile_path", "Dockerfile")
            dockerfile_path = os.path.join(repo_root, dockerfile)
            if image and tag:
                new_content = rules.bump_docker_base_image_content(dockerfile_path, image, tag)
                file_path = dockerfile_path

        if new_content is not None:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(new_content)
            log.info("patch_applied")
            return new_content
    except Exception as e:
        log.error("patch_application_error", error=str(e))
    
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Enterprise Autofixer CLI")
    parser.add_argument("finding_json", help="Path to normalized finding JSON")
    parser.add_argument("--repo", default=".", help="Path to repo root to modify")
    parser.add_argument("--sonar-report", help="Optional Sonar JSON report to normalize")
    parser.add_argument("--use-llm", action="store_true", help="Use LLM-assisted patch generation")
    parser.add_argument("--sandbox-cmd", help="Command to run in sandbox after applying patch")
    parser.add_argument("--pr", action="store_true", help="Create a GitHub PR")
    parser.add_argument("--repo-full-name", help="GitHub repo full name (owner/repo)")
    parser.add_argument("--github-token", help="GitHub token (overrides secret manager)")
    parser.add_argument("--local-commit", action="store_true", help="Commit changes locally")
    args = parser.parse_args()

    try:
        with open(args.finding_json, "r", encoding="utf-8") as fh:
            finding = json.load(fh)
    except Exception as e:
        logger.error("failed_to_load_finding", path=args.finding_json, error=str(e))
        sys.exit(1)

    if args.sonar_report:
        report = sonar_connector.load_sonar_report(args.sonar_report)
        sonar_finding = sonar_connector.find_top_issue(report)
        if sonar_finding:
            finding = sonar_finding
            logger.info("sonar_finding_normalized", finding_id=finding.get("finding_id"))

    findings = finding if isinstance(finding, list) else [finding]
    all_success = True

    for item in findings:
        if not isinstance(item, dict):
            logger.error("invalid_finding_format", finding=item)
            all_success = False
            continue

        patch = process_finding(item, args.repo, use_llm=args.use_llm)
        logger.info("proposed_patch", diff=patch, finding_id=item.get("finding_id"))

        applied_content = apply_patch(args.repo, item, use_llm=args.use_llm)
        if not applied_content:
            logger.error("patch_not_applied", finding_id=item.get("finding_id"))
            all_success = False
            continue

        if args.local_commit:
            if vcs_connector.ensure_repo_initialized(args.repo):
                branch = f"autofix/{item.get('finding_id', 'auto')}"
                vcs_connector.create_branch(args.repo, branch)
                res = vcs_connector.commit_patch(args.repo, f"Autofix: {item.get('finding_id')}")
                logger.info("local_commit_success", branch=branch, result=res)

        if args.sandbox_cmd:
            parts = args.sandbox_cmd.strip().split()
            logger.info("starting_sandbox_verification", command=parts, finding_id=item.get("finding_id"))
            result = sandbox_runner.execute_in_sandbox(parts, args.repo)
            logger.info("sandbox_result", **result, finding_id=item.get("finding_id"))
            if result["returncode"] != "0":
                logger.error("sandbox_verification_failed", finding_id=item.get("finding_id"))

        if args.pr:
            token = args.github_token or secrets.get_token()
            if not token:
                logger.error("missing_github_token", finding_id=item.get("finding_id"))
                all_success = False
                continue

            if not args.repo_full_name:
                logger.error("missing_repo_full_name", finding_id=item.get("finding_id"))
                all_success = False
                continue

            from . import github_connector
            path = item.get("path")
            file_rel_path = path if path and not os.path.isabs(path) else os.path.relpath(path, args.repo)
            res = github_connector.create_pr_from_content(
                args.repo_full_name,
                "main",
                f"autofix/{item.get('finding_id', 'auto')}",
                file_rel_path,
                applied_content,
                f"Autofix: {item.get('finding_id')}",
                f"Autofix: {item.get('finding_id')}",
                f"Autogenerated fix for {item.get('finding_id')}",
                token
            )
            logger.info("pr_creation_result", result=res, finding_id=item.get("finding_id"))

    if not all_success:
        sys.exit(1)


if __name__ == "__main__":
    main()
