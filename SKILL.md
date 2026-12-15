# Reinstall AI Skill (`reinstall`)

Inspects the project repository, detects its underlying technology stack (Node.js, Python, Java/Spring Boot, Docker, etc.), and generates self-contained setup scripts (`reinstall.bat`, `reinstall.sh`, `reinstall.md`).

## Commands

- `/reinstall bat` - Generates `reinstall.bat` for Windows (`cmd.exe` / PowerShell).
- `/reinstall sh` - Generates `reinstall.sh` for macOS & Linux (`bash` / `zsh`).
- `/reinstall md` - Generates `reinstall.md` setup blueprint for AI agents and humans.
- `/reinstall all` - Generates `reinstall.bat`, `reinstall.sh`, and `reinstall.md` simultaneously.
- `/reinstall preview` - Dry-run mode: prints detected stack, versions, and planned steps in chat.
- `/reinstall version` - Displays the currently installed skill version.

## Execution Rules for AI Agents
1. When invoked with `/reinstall <target>`, run the python tool stack detector (`python src/cli.py <target>`).
2. Ensure generated scripts are idempotent and verify runtimes (`java`, `node`, `python`, etc.) before installing packages.
3. Never copy secret values from active `.env` files—only extract keys into `.env.example`.
