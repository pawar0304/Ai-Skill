import unittest
import tempfile
import json
from pathlib import Path

from src.detector import StackDetector
from src.generator_bat import WindowsScriptGenerator
from src.generator_sh import ShellScriptGenerator
from src.generator_md import MarkdownBlueprintGenerator

class TestReinstallSkill(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_detect_node_spring_python(self):
        # Create package.json
        pkg_data = {"engines": {"node": ">=18"}, "dependencies": {"express": "^4.18.0"}}
        (self.root / "package.json").write_text(json.dumps(pkg_data), encoding="utf-8")
        (self.root / "package-lock.json").write_text("{}", encoding="utf-8")

        # Create requirements.txt
        (self.root / "requirements.txt").write_text("flask==3.0.0\nrequests==2.31.0", encoding="utf-8")

        # Create pom.xml with Spring Boot
        pom_content = """<project>
            <properties>
                <java.version>17</java.version>
            </properties>
            <dependencies>
                <dependency>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-starter</artifactId>
                </dependency>
            </dependencies>
        </project>"""
        (self.root / "pom.xml").write_text(pom_content, encoding="utf-8")

        # Create .env.example
        (self.root / ".env.example").write_text("DATABASE_URL=postgres://localhost\nJWT_SECRET=supersecret", encoding="utf-8")

        detector = StackDetector(self.root)
        stack = detector.detect()

        self.assertIsNotNone(stack["node"])
        self.assertEqual(stack["node"]["package_manager"], "npm")
        self.assertIsNotNone(stack["python"])
        self.assertEqual(stack["python"]["manifest"], "requirements.txt")
        self.assertIsNotNone(stack["java"])
        self.assertEqual(stack["java"]["build_tool"], "spring-boot-maven")
        self.assertEqual(stack["java"]["java_version"], "17")
        self.assertEqual(stack["env_keys"], ["DATABASE_URL", "JWT_SECRET"])

        # Test Generators
        bat_gen = WindowsScriptGenerator(stack)
        bat_script = bat_gen.generate()
        self.assertIn("node", bat_script.lower())
        self.assertIn("python", bat_script.lower())
        self.assertIn("java", bat_script.lower())

        sh_gen = ShellScriptGenerator(stack)
        sh_script = sh_gen.generate()
        self.assertIn("#!/usr/bin/env bash", sh_script)

        md_gen = MarkdownBlueprintGenerator(stack)
        md_blueprint = md_gen.generate()
        self.assertIn("Reinstall Setup Blueprint", md_blueprint)
        self.assertIn("DATABASE_URL", md_blueprint)

if __name__ == "__main__":
    unittest.main()
