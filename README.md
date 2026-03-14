# Autonomous Auto Fixer — Enterprise Edition

An enterprise-grade, autonomous security and code quality remediation agent.

## 🚀 Key Enterprise Features

- **AST-Aware Patching:** Robust Python code modifications using `LibCST`.
- **Docker-Based Sandboxing:** Isolated execution of verification commands in ephemeral containers.
- **Structured JSON Logging:** Full auditability and machine-readable logs via `structlog`.
- **Secure Secret Management:** Abstraction layer for enterprise credential stores.

## 🛠 Quick Start

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run a sample enterprise autofix with Docker verification:

```bash
# Ensure Docker is running locally
python3 -m src.autofixer.cli sample_finding.json --repo sample_repo --sandbox-cmd "python3 -m py_compile foo.py"
```

## 📁 Core Architecture

- `src/autofixer/cli.py` — orchestrator with structured JSON logging.
- `src/autofixer/rules.py` — AST-aware `LibCST` transformers for fixes.
- `src/autofixer/sandbox_runner.py` — Secure Docker-based runner.
- `src/autofixer/secrets.py` — abstraction for secure credential retrieval.
- `src/autofixer/sonar_connector.py` — finding normalization logic.
- `src/autofixer/vcs_connector.py` — Local Git branch and commit helpers.
- `src/autofixer/llm_patch_generator.py` — prototype for LLM-assisted patching.
- `src/autofixer/github_connector.py` — PR creation connector.

## 🧭 Design Principles

- **Safety First:** All code edits are AST-validated.
- **Isolation:** Verification commands are containerized to prevent host environment pollution or risk.
- **Auditability:** Every step in the remediation lifecycle is logged with unique finding IDs.

## ✅ Future Roadmap

1. **Distributed Scale:** Migrate CLI to a task-queue architecture (Celery/RabbitMQ).
2. **Advanced Intelligence:** RAG-based LLM context to handle complex refactors.
3. **Scanner Expansion:** Native support for Snyk, Semgrep, and GitHub Advanced Security.
4. **Governance:** OPA-based auto-merge policies and cost controls.
5. **Persistence:** Centralized tracking and metrics via a PostgreSQL database.

---
For more detailed instructions, see [GEMINI.md](./GEMINI.md).
