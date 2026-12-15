import os
from typing import Dict, Any

class WindowsScriptGenerator:
    def __init__(self, stack: Dict[str, Any]):
        self.stack = stack

    def generate(self) -> str:
        lines = [
            "@echo off",
            "setlocal EnableDelayedExpansion",
            "echo.",
            "echo ====================================================",
            "echo   Reinstall Environment Setup (Windows)",
            "echo ====================================================",
            "echo."
        ]

        step = 1

        # Environment files (.env.example -> .env)
        env_keys = self.stack.get("env_keys", [])
        if env_keys:
            lines.append(f"echo [{step}/5] Checking Environment Configuration (.env)...")
            lines.append("if not exist .env (")
            lines.append("    if exist .env.example (")
            lines.append("        copy .env.example .env >nul")
            lines.append("        echo Created .env from .env.example.")
            lines.append("    ) else (")
            lines.append("        echo Creating new .env file with detected keys...")
            for key in env_keys:
                lines.append(f"        echo {key}= >> .env")
            lines.append("        echo Created .env with keys: " + ", ".join(env_keys))
            lines.append("    )")
            lines.append(") else (")
            lines.append("    echo .env already exists. Skipping.")
            lines.append(")")
            lines.append("echo.")
            step += 1

        # Node.js
        node = self.stack.get("node")
        if node:
            pm = node.get("package_manager", "npm")
            lines.append(f"echo [{step}/5] Checking Node.js runtime and dependencies ({pm})...")
            lines.append("where node >nul 2>&1")
            lines.append("if %errorlevel% neq 0 (")
            lines.append("    echo [ERROR] Node.js is not installed or not in PATH.")
            lines.append("    echo Please install Node.js LTS from https://nodejs.org/ or via 'winget install OpenJS.NodeJS.LTS'")
            lines.append("    exit /b 1")
            lines.append(")")
            lines.append("if exist node_modules (")
            lines.append("    echo node_modules already exists. Skipping install (delete node_modules to force reinstall).")
            lines.append(") else (")
            if pm == "pnpm":
                lines.append("    pnpm install")
            elif pm == "yarn":
                lines.append("    yarn install")
            elif pm == "bun":
                lines.append("    bun install")
            else:
                lines.append("    npm ci || npm install")
            lines.append(")")
            lines.append("echo.")
            step += 1

        # Python
        python = self.stack.get("python")
        if python:
            lines.append(f"echo [{step}/5] Checking Python runtime and virtual environment...")
            lines.append("where python >nul 2>&1")
            lines.append("if %errorlevel% neq 0 (")
            lines.append("    echo [ERROR] Python is not installed or not in PATH.")
            lines.append("    echo Please install Python from https://www.python.org/ or via 'winget install Python.Python.3.11'")
            lines.append("    exit /b 1")
            lines.append(")")
            lines.append("if not exist .venv (")
            lines.append("    python -m venv .venv")
            lines.append("    echo Created virtual environment in .venv.")
            lines.append(")")
            lines.append("call .venv\\Scripts\\activate.bat")
            lines.append("python -m pip install --upgrade pip")
            if python.get("manifest") == "requirements.txt":
                lines.append("if exist requirements.txt pip install -r requirements.txt")
            elif "pyproject.toml" in python.get("manifest", ""):
                lines.append("pip install -e .")
            lines.append("echo.")
            step += 1

        # Java / Spring Boot
        java = self.stack.get("java")
        if java:
            req_ver = java.get("java_version", "17")
            build_tool = java.get("build_tool", "maven")
            wrapper = java.get("wrapper", False)
            lines.append(f"echo [{step}/5] Checking Java runtime (JDK {req_ver}) and build tool ({build_tool})...")
            lines.append("where java >nul 2>&1")
            lines.append("if %errorlevel% neq 0 (")
            lines.append("    echo [ERROR] Java JDK is not installed or not in PATH.")
            lines.append(f"    echo Please install Java JDK {req_ver} (e.g. Eclipse Temurin JDK {req_ver}) and ensure JAVA_HOME is set.")
            lines.append("    exit /b 1")
            lines.append(")")
            if wrapper:
                if "maven" in build_tool:
                    lines.append("call mvnw.cmd clean process-test-resources dependency:resolve")
                else:
                    lines.append("call gradlew.bat classes")
            else:
                if "maven" in build_tool:
                    lines.append("mvn clean process-test-resources dependency:resolve")
                else:
                    lines.append("gradle classes")
            lines.append("echo.")
            step += 1

        lines.append("echo ====================================================",)
        lines.append("echo   Environment setup completed successfully!")
        lines.append("echo ====================================================",)
        lines.append("exit /b 0")

        return "\n".join(lines) + "\n"
