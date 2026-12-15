import sys
import argparse
from pathlib import Path

from src.detector import StackDetector
from src.generator_bat import WindowsScriptGenerator
from src.generator_sh import ShellScriptGenerator
from src.generator_md import MarkdownBlueprintGenerator

def main():
    parser = argparse.ArgumentParser(description="Reinstall AI Skill CLI")
    parser.add_argument("command", nargs="?", default="all", choices=["bat", "sh", "md", "all", "preview", "version"])
    parser.add_argument("--dir", default=".", help="Target repository directory")
    
    args = parser.parse_args()
    target_dir = args.dir

    if args.command == "version":
        version_path = Path(__file__).parent.parent / "VERSION"
        ver = version_path.read_text(encoding="utf-8").strip() if version_path.exists() else "1.0.0"
        print(f"reinstall-skill v{ver}")
        return

    detector = StackDetector(target_dir)
    stack = detector.detect()

    if args.command == "preview":
        print("=== Reinstall Stack Preview ===")
        print(f"Node.js: {stack.get('node')}")
        print(f"Python: {stack.get('python')}")
        print(f"Java: {stack.get('java')}")
        print(f"Docker: {stack.get('docker')}")
        print(f"Env Keys: {stack.get('env_keys')}")
        print(f"Warnings: {stack.get('lockfile_warnings')}")
        return

    root = Path(target_dir).resolve()

    if args.command in ["bat", "all"]:
        gen_bat = WindowsScriptGenerator(stack)
        bat_content = gen_bat.generate()
        bat_path = root / "reinstall.bat"
        bat_path.write_text(bat_content, encoding="utf-8")
        print(f"Generated {bat_path}")

    if args.command in ["sh", "all"]:
        gen_sh = ShellScriptGenerator(stack)
        sh_content = gen_sh.generate()
        sh_path = root / "reinstall.sh"
        sh_path.write_text(sh_content, encoding="utf-8")
        print(f"Generated {sh_path}")

    if args.command in ["md", "all"]:
        gen_md = MarkdownBlueprintGenerator(stack)
        md_content = gen_md.generate()
        md_path = root / "reinstall.md"
        md_path.write_text(md_content, encoding="utf-8")
        print(f"Generated {md_path}")

if __name__ == "__main__":
    main()
