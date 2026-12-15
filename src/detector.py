import os
import json
from pathlib import Path
from typing import Dict, Any, List, Optional

class StackDetector:
    def __init__(self, root_dir: str = "."):
        self.root_dir = Path(root_dir).resolve()

    def detect(self) -> Dict[str, Any]:
        return {
            "node": self._detect_node(),
            "python": self._detect_python(),
            "java": self._detect_java(),
            "docker": self._detect_docker(),
            "env_keys": self._detect_env_keys(),
            "lockfile_warnings": self._detect_lockfile_warnings()
        }

    def _detect_node(self) -> Optional[Dict[str, Any]]:
        pkg_path = self.root_dir / "package.json"
        if not pkg_path.exists():
            return None
        info = {"manifest": "package.json", "package_manager": "npm", "engines": {}, "dependencies": {}}
        try:
            with open(pkg_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                info["engines"] = data.get("engines", {})
                info["dependencies"] = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
        except Exception:
            pass
        if (self.root_dir / "pnpm-lock.yaml").exists():
            info["package_manager"] = "pnpm"
        elif (self.root_dir / "yarn.lock").exists():
            info["package_manager"] = "yarn"
        elif (self.root_dir / "bun.lockb").exists():
            info["package_manager"] = "bun"
        elif (self.root_dir / "package-lock.json").exists():
            info["package_manager"] = "npm"
        return info

    def _detect_python(self) -> Optional[Dict[str, Any]]:
        has_req = (self.root_dir / "requirements.txt").exists()
        has_pyproj = (self.root_dir / "pyproject.toml").exists()
        has_poetry = (self.root_dir / "poetry.lock").exists()
        has_pipfile = (self.root_dir / "Pipfile").exists()
        if not (has_req or has_pyproj or has_poetry or has_pipfile):
            return None
        pm = "pip"
        if has_poetry:
            pm = "poetry"
        elif has_pyproj:
            pm = "poetry/pip"
        elif has_pipfile:
            pm = "pipenv"
        return {
            "manifest": "requirements.txt" if has_req else ("pyproject.toml" if has_pyproj else "Pipfile"),
            "package_manager": pm
        }

    def _detect_java(self) -> Optional[Dict[str, Any]]:
        has_pom = (self.root_dir / "pom.xml").exists()
        has_gradle = (self.root_dir / "build.gradle").exists() or (self.root_dir / "build.gradle.kts").exists()
        if not (has_pom or has_gradle):
            return None
        build_tool = "maven" if has_pom else "gradle"
        java_version = "17"
        if has_pom:
            try:
                content = (self.root_dir / "pom.xml").read_text(encoding="utf-8")
                if "spring-boot" in content:
                    build_tool = "spring-boot-maven"
                if "<java.version>21</java.version>" in content or "<maven.compiler.source>21</maven.compiler.source>" in content:
                    java_version = "21"
                elif "<java.version>17</java.version>" in content or "<maven.compiler.source>17</maven.compiler.source>" in content:
                    java_version = "17"
            except Exception:
                pass
        if has_gradle:
            for gf in ["build.gradle", "build.gradle.kts"]:
                gf_path = self.root_dir / gf
                if gf_path.exists():
                    try:
                        content = gf_path.read_text(encoding="utf-8")
                        if "spring-boot" in content:
                            build_tool = "spring-boot-gradle"
                        if "JavaVersion.VERSION_21" in content or "version = '21'" in content:
                            java_version = "21"
                        elif "JavaVersion.VERSION_17" in content or "version = '17'" in content:
                            java_version = "17"
                    except Exception:
                        pass
        wrapper = False
        if build_tool.startswith("maven") and (self.root_dir / "mvnw").exists():
            wrapper = True
        elif build_tool.startswith("gradle") and (self.root_dir / "gradlew").exists():
            wrapper = True
        return {
            "build_tool": build_tool,
            "java_version": java_version,
            "wrapper": wrapper
        }

    def _detect_docker(self) -> Optional[Dict[str, Any]]:
        has_dockerfile = (self.root_dir / "Dockerfile").exists()
        has_compose = (self.root_dir / "docker-compose.yml").exists() or (self.root_dir / "docker-compose.yaml").exists()
        if not (has_dockerfile or has_compose):
            return None
        return {"dockerfile": has_dockerfile, "compose": has_compose}

    def _detect_env_keys(self) -> List[str]:
        keys = set()
        for ef in [".env.example", ".env.template", ".env"]:
            ef_path = self.root_dir / ef
            if ef_path.exists():
                try:
                    for line in ef_path.read_text(encoding="utf-8").splitlines():
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            keys.add(line.split("=")[0].strip())
                except Exception:
                    pass
        return sorted(list(keys))

    def _detect_lockfile_warnings(self) -> List[str]:
        warnings = []
        lockfiles = [lf for lf in ["package-lock.json", "yarn.lock", "pnpm-lock.yaml"] if (self.root_dir / lf).exists()]
        if len(lockfiles) > 1:
            warnings.append(f"Multiple Node lockfiles detected ({', '.join(lockfiles)}).")
        return warnings
