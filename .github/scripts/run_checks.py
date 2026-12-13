import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

CHECKS = (
    ("Black", ["black", "--check", "--diff", "src", "tests"]),
    ("Flake8", ["flake8", "src", "--extend-ignore=CCR001"]),
    (
        "Когнитивная сложность",
        ["flake8", "src", "--select=CCR001", "--max-cognitive-complexity=7"],
    ),
    ("Pyrefly", ["pyrefly", "check"]),
    ("Vulture", ["vulture", "src", "vulture_whitelist.py"]),
    ("Bandit", ["bandit", "-r", "src"]),
    ("pytest", [sys.executable, "-m", "pytest", "-q"]),
)


def markdown_log(output: str) -> str:
    output = output.rstrip() or "(консольный вывод отсутствует)"
    longest_run = max((len(run) for run in re.findall(r"`+", output)), default=0)
    fence = "`" * max(3, longest_run + 1)
    return f"{fence}text\n{output}\n{fence}\n"


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    report = root / "reports" / "static-analysis.md"
    report.parent.mkdir(exist_ok=True)
    environment = os.environ.copy()
    environment["PYTHONUTF8"] = "1"
    with report.open("w", encoding="utf-8") as stream:
        context = (
            "GitHub Actions" if os.getenv("GITHUB_ACTIONS") else "локальный запуск"
        )
        stream.write(f"# Результаты проверок\n\nСреда — {context}.\n\n")
        for number, (name, command) in enumerate(CHECKS, start=1):
            command_text = shlex.join(command)
            if command[0] == sys.executable:
                command_text = shlex.join(["python", *command[1:]])
            print(f"[{number}/{len(CHECKS)}] {name}: {command_text}", flush=True)
            result = subprocess.run(
                command,
                cwd=root,
                env=environment,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            print(result.stdout, end="")
            stream.write(
                f"## {number}. {name}\n\n"
                f"Команда — `{command_text}`\n\n"
                f"Код возврата — **{result.returncode}**\n\n"
                f"{markdown_log(result.stdout)}\n"
            )
            if result.returncode:
                stream.write("Цепочка остановлена на первой неуспешной проверке.\n")
                return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
