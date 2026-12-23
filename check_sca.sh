#!/bin/bash
# Запуск из корня sca-demo с заранее подготовленной базой NVD.
set -eu
DC=${DC:-"$HOME/ib/dependency-check/bin/dependency-check.sh"}
if [ ! -x "$DC" ]; then
  echo "ERROR: Dependency-Check недоступен. Старый отчёт не использован." >&2
  exit 2
fi
if [ ! -d lib ] || [ ! -f package-lock.json ] || [ ! -d node_modules ] || [ ! -f requirements.txt ]; then
  echo "ERROR: подготовьте lib, node_modules и манифесты" >&2
  exit 2
fi
ls lib/*.jar >/dev/null 2>&1 || exit 2
: "${DC_DATA:?Укажите путь к рабочей копии базы NVD}"
out=$(mktemp -d "report-gate-XXXXXXXX") || exit 2
echo "Report: $out"
"$DC" --data "$DC_DATA" --noupdate --project sca-demo \
  --scan lib --scan node_modules --scan package-lock.json --scan requirements.txt \
  --enableExperimental --disableCentral --disableOssIndex \
  --suppression dependency-check-suppression.xml \
  -f HTML -f JSON -f SARIF --out "$out" || {
    echo "ERROR: сбой Dependency-Check, код $?" >&2
    exit 2
  }
exec python3 sca_gate.py "$out/dependency-check-report.json"
