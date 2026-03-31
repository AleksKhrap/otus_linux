import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path


def truncate_command(command: str, limit: int = 20) -> str:
    return command[:limit]


def parse_ps_aux() -> list[dict[str, str]]:
    result = subprocess.run(
        ["ps", "aux"],
        capture_output=True,
        text=True,
        check=True,
    )

    lines = result.stdout.strip().splitlines()
    if len(lines) < 2:
        return []

    processes = []

    for line in lines[1:]:
        parts = line.split(maxsplit=10)
        if len(parts) < 11:
            continue

        process = {
            "user": parts[0],
            "cpu": parts[2],
            "mem": parts[3],
            "command": parts[10],
        }
        processes.append(process)

    return processes


def get_mem(proc):
    return float(proc["mem"])


def get_cpu(proc):
    return float(proc["cpu"])


def build_report(processes: list[dict[str, str]]) -> str:
    users = sorted({proc["user"] for proc in processes})
    process_count = len(processes)

    user_processes = Counter(proc["user"] for proc in processes)

    total_mem = sum(float(proc["mem"]) for proc in processes)
    total_cpu = sum(float(proc["cpu"]) for proc in processes)

    max_mem_process = max(processes, key=get_mem, default=None)
    max_cpu_process = max(processes, key=get_cpu, default=None)

    max_mem_command = truncate_command(max_mem_process["command"]) if max_mem_process else ""
    max_cpu_command = truncate_command(max_cpu_process["command"]) if max_cpu_process else ""

    report_lines = [
        "Отчёт о состоянии системы:",
        f"Пользователи системы: {', '.join(repr(user) for user in users)}",
        f"Процессов запущено: {process_count}\n",
        "Пользовательских процессов:",
    ]

    for user, count in sorted(user_processes.items()):
        report_lines.append(f"{user}: {count}")

    report_lines.extend(
        [
            "",
            f"Всего памяти используется: {total_mem:.1f}%",
            f"Всего CPU используется: {total_cpu:.1f}%",
            f"Больше всего памяти использует: {max_mem_command}",
            f"Больше всего CPU использует: {max_cpu_command}",
        ]
    )

    return "\n".join(report_lines)


def save_report(report: str) -> Path:
    filename = datetime.now().strftime("%d-%m-%Y_%H-%M-scan.txt")
    filepath = Path(filename)
    filepath.write_text(report, encoding="utf-8")
    return filepath


def main() -> None:
    processes = parse_ps_aux()
    report = build_report(processes)
    print(report)

    saved_file = save_report(report)
    print(f"\nОтчёт сохранён в файл: {saved_file}")


if __name__ == "__main__":
    main()
