import os
from pathlib import Path

LOGS = Path("ci-logs")
REPORT = Path("static-analysis-report.md")

SECTIONS = [
    ("1. black", "01-black", "black --check --diff src tests"),
    ("2. flake8", "02-flake8", "flake8 src --extend-ignore=CCR001"),
    (
        "3. flake8-cognitive-complexity",
        "03-cognitive",
        "flake8 src --max-cognitive-complexity=7 --select=CCR001",
    ),
    ("4. pyrefly", "04-pyrefly", "pyrefly check --config pyrefly.toml"),
    ("5. vulture", "05-vulture", "vulture src"),
    ("6. bandit", "06-bandit", "bandit -r src"),
    ("7. pytest", "07-pytest", "pytest -ra"),
    ("Дополнительно. vulture tests", "08-vulture-tests", "vulture tests"),
    ("Дополнительно. bandit tests", "09-bandit-tests", "bandit -r tests"),
]


def fence(text: str) -> str:
    tick = "```"
    while tick in text:
        tick += "`"
    body = text.rstrip() or "(пустой вывод)"
    return f"{tick}text\n{body}\n{tick}\n"


def build_report() -> str:
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    sha = os.environ.get("GITHUB_SHA", "")
    event = os.environ.get("GITHUB_EVENT_NAME", "")
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    run_url = f"{server}/{repo}/actions/runs/{run_id}" if repo and run_id else ""

    parts = [
        "# Фактический отчёт статического анализа",
        "",
        f"- Репозиторий: `{repo}`",
        f"- Коммит: `{sha}`",
        f"- Событие: `{event}`",
        f"- Прогон: {run_url}",
        "",
        "Проверки выполняются по порядку. Ненулевой код возврата останавливает цепочку.",
        "",
    ]

    versions = LOGS / "versions.txt"
    if versions.exists():
        parts.append("## Версии инструментов")
        parts.append("")
        parts.append(fence(versions.read_text(encoding="utf-8", errors="replace")))

    for title, stem, command in SECTIONS:
        output = LOGS / f"{stem}.txt"
        exit_file = LOGS / f"{stem}.exit"
        parts.append(f"## {title}")
        parts.append("")
        parts.append(f"Команда: `{command}`")
        parts.append("")
        if not output.exists():
            parts.append("Шаг не запускался.")
            parts.append("")
            continue
        exit_code = exit_file.read_text(encoding="utf-8").strip() if exit_file.exists() else "?"
        parts.append(f"Код возврата: `{exit_code}`")
        parts.append("")
        parts.append(fence(output.read_text(encoding="utf-8", errors="replace")))

    return "\n".join(parts)


def main() -> None:
    REPORT.write_text(build_report(), encoding="utf-8")


if __name__ == "__main__":
    main()
