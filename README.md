# Reinstall AI Skill

**`reinstall`** is a zero-GUI developer productivity AI skill that inspects software repositories, detects technology stacks and runtimes, and generates deterministic, self-contained, idempotent setup scripts and AI blueprints.

## Features
- **Zero-Token Setup Scripts:** `reinstall.bat` (Windows) and `reinstall.sh` (macOS/Linux) run without LLM inference.
- **Manifest-First Detection:** Inspects `package.json`, `pom.xml`, `build.gradle`, `requirements.txt`, `pyproject.toml`, `Dockerfile`, and more.
- **Idempotency:** Skips already-installed runtimes, existing virtual environments (`.venv`), and up-to-date dependency directories (`node_modules`).
- **Secret Safety:** Extracts environment variable keys without copying sensitive values.

## Installation
Add the skill to your AI agent environment:
```bash
git clone https://github.com/your-username/ai-skill-reinstall.git
```

## Usage
Inside your AI coding assistant:
- `/reinstall all`
- `/reinstall preview`
