import os
from typing import Dict, Any

class ShellScriptGenerator:
    def __init__(self, stack: Dict[str, Any]):
        self.stack = stack

    def generate(self) -> str:
        lines = [
            "#!/usr/bin/env bash",
            "set -euo pipefail",
            "",
            "echo \"==================================================\"",
            "echo \"  Reinstall Environment Setup (macOS / Linux)\"",
            "echo \"==================================================\"",
            "echo \"\""
        ]

        step = 1

        # Environment files
        env_keys = self.stack.get("env_keys", [])
        if env_keys:
            lines.append(f"echo \"[{step}/5] Checking Environment Configuration (.env)...\"")
            lines.append("if [ ! -f .env ]; then")
            lines.append("    if [ -f .env.example ]; then")
            lines.append("        cp .env.example .env")
            lines.append("        echo \"Created .env from .env.example.\"")
            lines.append("    else")
            lines.append("        echo \"Creating new .env file with detected keys...\"")
            for key in env_keys:
                lines.append(f"        echo \"{key}=\" >> .env")
            lines.append("        echo \"Created .env with keys: " + ", ".join(env_keys) + "\"")
            lines.append("    fi")
            lines.append("else")
            lines.append("    echo \".env already exists. Skipping.\"")
            lines.append("fi")
            lines.append("echo \"\"")
            step += 1

        # Node.js
        node = self.stack.get("node")
        if node:
            pm = node.get("package_manager", "npm")
            lines.append(f"echo \"[{step}/5] Checking Node.js runtime and dependencies ({pm})...\"")
            lines.append("if ! command -v node &> /dev/null; then")
            lines.append("    echo \"[ERROR] Node.js is not installed or not in PATH.\"")
            lines.append("    echo \"Please install Node.js LTS (e.g. via nvm, brew install node, or apt).\"")
            lines.append("    exit 1")
            lines.append("fi")
            lines.append("if [ -d \"node_modules\" ]; then")
            lines.append("    echo \"node_modules already exists. Skipping install.\"")
            lines.append("else")
            if pm == "pnpm":
                lines.append("    pnpm install")
            elif pm == "yarn":
                lines.append("    yarn install")
            elif pm == "bun":
                lines.append("    bun install")
            else:
                lines.append("    npm ci || npm install")
            lines.append("fi")
            lines.append("echo \"\"")
            step += 1

        # Python
        python = self.stack.get("python")
        if python:
            lines.append(f"echo \"[{step}/5] Checking Python runtime and virtual environment...\"")
            lines.append("if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then")
            lines.append("    echo \"[ERROR] Python is not installed or not in PATH.\"")
            lines.append("    echo \"Please install Python 3.x.\"")
            lines.append("    exit 1")
            lines.append("fi")
            lines.append("PYTHON_CMD=$(command -v python3 || command -v python)")
            lines.append("if [ ! -d \".venv\" ]; then")
            lines.append("    $PYTHON_CMD -m venv .venv")
            lines.append("    echo \"Created virtual environment in .venv.\"")
            lines.append("fi")
            lines.append("source .venv/bin/activate")
            lines.append("python -m pip install --upgrade pip")
            if python.get("manifest") == "requirements.txt":
                lines.append("if [ -f requirements.txt ]; then pip install -r requirements.txt; fi")
            elif "pyproject.toml" in python.get("manifest", ""):
                lines.append("pip install -e .")
            lines.append("echo \"\"")
            step += 1

        # Java / Spring Boot
        java = self.stack.get("java")
        if java:
            req_ver = java.get("java_version", "17")
            build_tool = java.get("build_tool", "maven")
            wrapper = java.get("wrapper", False)
            lines.append(f"echo \"[{step}/5] Checking Java runtime (JDK {req_ver}) and build tool ({build_tool})...\"")
            lines.append("if ! command -v java &> /dev/null; then")
            lines.append("    echo \"[ERROR] Java JDK is not installed or not in PATH.\"")
            lines.append(f"    echo \"Please install Java JDK {req_ver} and ensure JAVA_HOME is set.\"")
            lines.append("    exit 1")
            lines.append("fi")
            if wrapper:
                if "maven" in build_tool:
                    lines.append("./mvnw clean process-test-resources dependency:resolve")
                else:
                    lines.append("./gradlew classes")
            else:
                if "maven" in build_tool:
                    lines.append("mvn clean process-test-resources dependency:resolve")
                else:
                    lines.append("gradle classes")
            lines.append("echo \"\"")
            step += 1

        lines.append("echo \"==================================================\"")
        lines.append("echo \"  Environment setup completed successfully!\"")
        lines.append("echo \"==================================================\"")
        lines.append("exit 0")

        return "\n".join(lines) + "\n"
