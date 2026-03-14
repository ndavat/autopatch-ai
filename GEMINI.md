# GEMINI.md

## Project Overview
**Autonomous Auto Fixer (Enterprise Edition)** is a robust, AI-driven platform designed to automatically remediate code quality and security findings. Transitioned from a prototype to an enterprise-grade solution, it emphasizes security, reliability, and observability through AST-aware patching and containerized isolation.

### Key Features
- **AST-Aware Patching:** Uses `LibCST` for robust, syntax-safe code transformations, replacing brittle string-based edits.
- **Secure Docker Sandboxing:** Executes verification commands (tests, linters) in isolated, network-restricted Docker containers.
- **Structured Logging:** Implements `structlog` for machine-readable JSON logs, providing full auditability of the remediation lifecycle.
- **Secure Secret Management:** Abstraction layer for fetching credentials (e.g., GitHub tokens) from enterprise secret stores.
- **Multi-Source Ingestion:** Normalizes findings from SonarQube, Mend (WhiteSource), and Trivy.

### Tech Stack
- **Language:** Python 3.x
- **Core Libraries:** `libcst` (AST transformations), `structlog` (logging), `PyGithub` (VCS), `requests` (API).
- **Isolation:** Docker.
- **Source Control:** Git / GitHub.

---

## Architecture & Core Components
The project follows a modular, enterprise-ready structure in `src/autofixer/`:

- `cli.py`: Orchestrates the workflow with structured logging and error handling.
- `rules.py`: Contains `LibCST` transformers for deterministic fixes (e.g., `UnusedImportTransformer`, `BareExceptTransformer`).
- `sandbox_runner.py`: Manages ephemeral Docker containers for secure patch verification.
- `secrets.py`: Provides an interface for secure credential retrieval.
- `llm_patch_generator.py`: Prototype for LLM-assisted complex patching.
- `sonar_connector.py` & `vcs_connector.py`: Integration layers for scanners and version control.

---

## Building and Running

### Setup
Requires Python 3.x and **Docker** for sandboxing.
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Usage
Run the CLI with structured logging enabled:
```bash
python3 -m src.autofixer.cli sample_finding.json --repo sample_repo --sandbox-cmd "python3 -m py_compile foo.py"
```

### Enterprise Commands
- **Run with Docker Verification:**
  ```bash
  python3 -m src.autofixer.cli sample_finding.json --repo sample_repo --sandbox-cmd "pytest tests/"
  ```
- **Create a GitHub PR (using secure secrets):**
  ```bash
  python3 -m src.autofixer.cli sample_finding.json --repo sample_repo --pr --repo-full-name "org/repo"
  ```

---

## Development Conventions
- **AST First:** Always use `LibCST` for Python code modifications. Avoid regex or string replacement for code.
- **Audit Trails:** Ensure all major actions are logged using `logger.info()` with relevant metadata (finding_id, repo, etc.).
- **Isolation:** Never run verification commands directly on the host; always use the `sandbox_runner`.
- **Security:** Do not hardcode tokens. Use `secrets.get_token()` or environment variables in dev.

---

## Roadmap (Phase 2 & 3)
- [ ] **Distributed Orchestration:** Move from CLI to a Worker/API architecture (Celery + RabbitMQ).
- [ ] **Policy Engine:** Integrate Open Policy Agent (OPA) for auto-approval rules.
- [ ] **Contextual LLM:** Implement RAG (Retrieval-Augmented Generation) to give LLMs more codebase context.
- [ ] **Persistence:** Add a PostgreSQL backend to track finding remediation history and metrics.
- [ ] **Extended Scanners:** Add Snyk and Checkmarx plugins.
