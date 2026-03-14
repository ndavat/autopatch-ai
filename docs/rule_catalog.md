# Detection-to-Fix Rule Catalog (Prototype)

This document lists prototype rules and the planned automatic fixes for SonarQube, Mend (WhiteSource), and Trivy findings. Rules are intentionally conservative: single-file, low-risk, and verifiable via linters/tests.

1) SonarQube (code quality rules)
- Rule id: `unused-import` — Fix: remove unused import line. (implemented)
- Rule id: `bare-except` — Fix: replace `except:` with `except Exception:` where safe.
- Rule id: `null-check-missing` — Fix: add a simple `if x is None: return` guard for trivial functions (opt-in).

2) Mend / WhiteSource (dependency vulnerabilities / outdated deps)
- Finding type: `dependency-vulnerability` — Fix: update dependency version in language-specific manifest (e.g., `requirements.txt`, `package.json`) to the minimal fixed version suggested by Mend.
- Safety: only apply patch if there is a single-line change and tests/lint pass in sandbox. Add a PR note with vulnerability CVE and link.

3) Trivy (container image vulnerabilities)
- Finding type: `trivy-base-image` — Fix: update `FROM` base image tag in `Dockerfile` to a patched base image tag (e.g., `python:3.11.6` → `python:3.11.7`).
- Finding type: `trivy-package` — Fix: bump affected package in container build manifest (if applicable) or advise patch via requirements update.

Normalization schema (input to rule handlers):
```
{
  "source": "sonar|mend|trivy",
  "finding_id": "...",
  "rule": "unused-import|dependency-vulnerability|trivy-base-image|...",
  "repo": "owner/repo",
  "path": "path/to/file",
  "line": 123,
  "metadata": { ... }
}
```

Implementation notes:
- All automated edits run in an ephemeral sandbox where linters and focused tests run.
- If sandbox fails, the system opens a draft PR with the proposed patch and a failure report, marking the finding for manual review.
- Keep audit trail: store original file SHA, patch diff, and finding fingerprint in PR body.
