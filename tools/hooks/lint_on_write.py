"""PostToolUse для Claude и Codex: проверка изменённых тестов.

Claude Code передает на stdin JSON с полем tool_input.file_path. Для PostToolUse код выхода 2
не отменяет запись, а показывает агенту stderr - он видит нарушения и исправляет их
(https://code.claude.com/docs/en/hooks).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    try:
        event = json.load(sys.stdin)
        data = event.get("tool_input", {})
        path = data.get("file_path", "")
        command = data.get("command", "")
        tool = event.get("tool_name", "")
    except (json.JSONDecodeError, AttributeError, TypeError):
        return 2
    paths = []
    if isinstance(path, str) and path:
        paths.append(path)
    if tool == "apply_patch" and isinstance(command, str):
        paths.extend(re.findall(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", command, re.M))
    # Shell writes have no reliable file_path. Scan the full suite after every Bash call.
    if tool == "Bash":
        targets = ["tests"]
    else:
        targets = []
        for path in paths:
            file = Path(path).resolve()
            try:
                rel = file.relative_to(ROOT)
            except ValueError:
                continue
            if rel.parts[0] == "tests" and "_bad_examples" not in rel.parts and rel.name.startswith("test_") and file.suffix == ".py" and file.exists():
                targets.append(str(file))
    if not targets:
        return 0
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "lint_tests.py"), *targets],
                            capture_output=True, text=True, cwd=ROOT)
    if result.returncode == 0:
        return 0
    print(f"Линтер тестов нашел нарушения в {', '.join(targets)} (правила - tests/AGENTS.md). Исправь их:\n"
          f"{result.stdout}{result.stderr}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
