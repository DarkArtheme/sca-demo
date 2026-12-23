"""Оценка свежего отчёта Dependency-Check. Ошибки проверки имеют отдельный код."""
import json
import sys
from pathlib import Path


def main(report):
    data = json.loads(Path(report).read_text(encoding="utf-8"))
    deps = data["dependencies"]
    if not isinstance(deps, list) or not deps or data.get("analysisExceptions"):
        raise ValueError("Нет проверенных зависимостей либо анализ завершён с ошибкой")
    findings = [v for dep in deps for v in dep.get("vulnerabilities", [])]
    values = []
    for row in findings:
        for field, attr in (("cvssv3", "baseScore"), ("cvssv4", "baseScore"), ("cvssv2", "score")):
            value = (row.get(field) or {}).get(attr)
            if value is not None:
                score = float(value)
                if not 0 <= score <= 10:
                    raise ValueError("Некорректная оценка CVSS")
                values.append(score)
                break
    high = sum(v >= 7 for v in values)
    critical = sum(v >= 9 for v in values)
    missing = len(findings) - len(values)
    print(f"Dependencies: {len(deps)} | Findings: {len(findings)} | No CVSS: {missing}")
    print(f"CVSS >= 7: {high} | CVSS >= 9: {critical}")
    if high:
        print("BLOCK: CVSS >= 7.0")
        return 1
    if missing:
        raise ValueError("Требуется проверка записей без CVSS")
    print("PASS: no findings with CVSS >= 7.0")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1]))
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
