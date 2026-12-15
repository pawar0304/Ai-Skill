# Reinstall AI Skill

**`reinstall`** is a zero-GUI developer productivity AI skill that inspects software repositories, detects technology stacks and runtimes, and generates deterministic, self-contained, idempotent setup scripts and AI blueprints.

## Features
- **Zero-Token Setup Scripts:** `reinstall.bat` (Windows) and `reinstall.sh` (macOS/Linux) run without LLM inference.
- **Manifest-First Detection:** Inspects `package.json`, `pom.xml`, `build.gradle`, `requirements.txt`, `pyproject.toml`, `Dockerfile`, and more.
- **Idempotency:** Skips already-installed runtimes, existing virtual environments (`.venv`), and up-to-date dependency directories (`node_modules`).
- **Secret Safety:** Extracts environment variable keys without copying sensitive values.

## Versions & Releases

| Version | Release Date | Description | Download Link |
| :--- | :--- | :--- | :--- |
| **v1.1.0** (Latest) | 2026-12-15 | Added manifest-first stack detector, Windows (`.bat`) & Linux/macOS (`.sh`) script generators, AI blueprint (`reinstall.md`), CLI, and unit tests. | [Download v1.1.0](https://github.com/pawar0304/Ai-Skill/releases/tag/v1.1.0) |
| **v1.0.0** | Initial | Initial AI Skill architecture and PRD documentation. | [Download v1.0.0](https://github.com/pawar0304/Ai-Skill/releases/tag/v1.0.0) |

## Installation
Add the skill to your AI agent environment:
```bash
git clone https://github.com/pawar0304/Ai-Skill.git
```

## Usage
Inside your AI coding assistant:
- `/reinstall all`
- `/reinstall preview`
- `/reinstall bat`
- `/reinstall sh`
- `/reinstall md`
- `/reinstall version`
