"""Generic VCS connector abstractions.

This module includes local Git helpers and high-level push/branch operations.
"""
import subprocess
from pathlib import Path
from typing import Dict, Optional


def run_git_command(args, repo_root: str, capture_output: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git"] + args,
        cwd=repo_root,
        capture_output=capture_output,
        text=True,
        check=False,
    )


def ensure_repo_initialized(repo_root: str) -> bool:
    result = run_git_command(["rev-parse", "--is-inside-work-tree"], repo_root)
    return result.returncode == 0


def create_branch(repo_root: str, branch: str, base_branch: str = "main") -> Dict[str, str]:
    # Create new branch from base
    run_git_command(["fetch", "origin", base_branch], repo_root)
    res = run_git_command(["checkout", "-B", branch, f"origin/{base_branch}"], repo_root)
    if res.returncode != 0:
        # fallback to creating from local branch
        run_git_command(["checkout", "-B", branch, base_branch], repo_root)
    return {"branch": branch}


def commit_patch(repo_root: str, message: str) -> Dict[str, str]:
    run_git_command(["add", "."] , repo_root)
    res = run_git_command(["commit", "-m", message], repo_root)
    if res.returncode != 0 and "nothing to commit" in (res.stderr or ""):
        return {"status": "nothing_to_commit", "message": res.stderr or ""}
    return {"status": "committed", "message": res.stdout + (res.stderr or "")}


def create_local_pr_link(repo_root: str, branch: str, base_branch: str = "main") -> Dict[str, str]:
    # Local workflow helper for branch name and message.
    return {
        "branch": branch,
        "base": base_branch,
        "url": f"local://{Path(repo_root).resolve()}?branch={branch}&base={base_branch}",
    }


def get_current_branch(repo_root: str) -> Optional[str]:
    res = run_git_command(["rev-parse", "--abbrev-ref", "HEAD"], repo_root)
    if res.returncode != 0:
        return None
    return (res.stdout or "").strip()
