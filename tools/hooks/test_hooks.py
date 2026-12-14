"""Проверки форматов событий Claude Code и Codex без записи в репозиторий."""
import io
import json
import unittest
from unittest.mock import patch

from tools.hooks import guard_git, lint_on_write


def run_hook(module, event):
    with patch("sys.stdin", io.StringIO(json.dumps(event))), patch("sys.stderr", new_callable=io.StringIO) as error:
        code = module.main()
        return code, error.getvalue()


class HookTests(unittest.TestCase):
    def test_git_guard_claude_and_codex(self):
        for agent in ("Claude", "Codex"):
            with self.subTest(agent=agent):
                event = {"tool_name": "Bash", "tool_input": {"command": "git commit --dry-run"}}
                with patch.dict("os.environ", {"ALLOW_GIT_WRITE": "0"}):
                    code, reason = run_hook(guard_git, event)
                self.assertEqual(code, 2)
                self.assertIn("BLOCKED", reason)
                event["tool_input"]["command"] = "git status"
                self.assertEqual(run_hook(guard_git, event)[0], 0)
                event["tool_input"]["command"] = "git.exe push --dry-run"
                with patch.dict("os.environ", {"ALLOW_GIT_WRITE": "0"}):
                    self.assertEqual(run_hook(guard_git, event)[0], 2)

    def test_lint_claude_file(self):
        event = {"tool_input": {"file_path": str(lint_on_write.ROOT / "tests/api/test_books.py")}}
        with patch.object(lint_on_write.subprocess, "run") as call:
            call.return_value.returncode = 1
            call.return_value.stdout = "T001"
            call.return_value.stderr = ""
            code, reason = run_hook(lint_on_write, event)
        self.assertEqual(code, 2)
        self.assertIn("T001", reason)
        self.assertTrue(call.call_args.args[0][-1].endswith("test_books.py"))

    def test_lint_codex_patch(self):
        event = {"tool_name": "apply_patch", "tool_input": {"command": "*** Begin Patch\n*** Update File: tests/api/test_books.py\n*** End Patch"}}
        with patch.object(lint_on_write.subprocess, "run") as call:
            call.return_value.returncode = 0
            self.assertEqual(run_hook(lint_on_write, event)[0], 0)
        self.assertTrue(call.call_args.args[0][-1].endswith("test_books.py"))

    def test_lint_codex_shell_scans_all_tests(self):
        event = {"tool_name": "Bash", "tool_input": {"command": "Set-Content tests/api/test_books.py 'bad'"}}
        with patch.object(lint_on_write.subprocess, "run") as call:
            call.return_value.returncode = 1
            call.return_value.stdout = "T001"
            call.return_value.stderr = ""
            self.assertEqual(run_hook(lint_on_write, event)[0], 2)
        self.assertEqual(call.call_args.args[0][-1], "tests")


if __name__ == "__main__":
    unittest.main()
