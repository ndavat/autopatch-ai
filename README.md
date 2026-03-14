# Autonomous Auto Fixer — Prototype

Minimal prototype scaffold for the Autonomous Auto Fixer hackathon project.

Quick start:

1. Create a virtual env and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the sample autofix simulation:

```bash
python -m src.autofixer.cli sample_finding.json --repo sample_repo
```

Files of interest:
- `src/autofixer/cli.py` — minimal CLI to simulate ingesting a finding and generating a patch.
- `sample_finding.json` — example finding payload.
- `sample_repo/` — small repository example used by the CLI.

This is a starting point. Next steps: add Sonar + VCS connectors, sandboxed runners, and LLM-assisted patch generator.
