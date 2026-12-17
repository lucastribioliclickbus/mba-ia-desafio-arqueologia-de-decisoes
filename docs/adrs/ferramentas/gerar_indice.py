import pathlib
import re
import sys

ADR_DIR = pathlib.Path(sys.argv[1]) / "docs" / "adrs"
SHORT = {
    1: "Monólito Laravel + Blade",
    2: "PostgreSQL",
    3: "Schema por clínica",
    4: "VPS única",
    5: "Lembrete síncrono no cron",
    6: "Fila Redis + worker",
    7: "Interface CanalLembrete",
    8: "SMS via Twilio",
    9: "API REST /api/v1",
    10: "Sanctum no app",
    11: "Migração para AWS",
    12: "Anexos no S3",
    13: "Sessões no Redis",
    14: "Criptografia de campos",
    15: "Schema único + tenant_id",
    16: "WhatsApp + fallback SMS",
}
ORDER = ["supersedes", "amends", "depends-on", "relates-to"]
LABEL = {"supersedes": "supersedes", "amends": "amends", "depends-on": "depends on", "relates-to": "relates to"}
INVERSE = {"superseded-by": "supersedes", "amended-by": "amends"}

rows = []
edges = set()
statuses = {}
for path in sorted(ADR_DIR.glob("ADR-*.md")):
    number = int(path.name[4:7])
    text = path.read_text()
    meta = dict(
        (k.strip(), v.strip().strip('"'))
        for k, _, v in (line.partition(":") for line in re.match(r"^---\n(.*?)\n---", text, re.S).group(1).splitlines())
    )
    title = re.search(r"^# ADR-\d{3}: (.+)$", text, re.M).group(1)
    statuses[number] = meta["status"]
    rows.append((number, title, meta["status"], meta["date"], path.name))
    for key in ORDER:
        for target in re.findall(r"ADR-(\d{3})", meta.get(key, "")):
            edges.add((number, key, int(target)))
    for key, forward in INVERSE.items():
        for target in re.findall(r"ADR-(\d{3})", meta.get(key, "")):
            edges.add((int(target), forward, number))

print("| # | ADR | Status | Data |")
print("|---|---|---|---|")
for number, title, status, date, name in rows:
    print(f"| {number:03d} | [{title}]({name}) | {status} | {date} |")
print()
print("```mermaid")
print("flowchart LR")
for number in sorted(statuses):
    print(f'    A{number:03d}["ADR-{number:03d}<br/>{SHORT[number]}"]')
for src, key, dst in sorted(edges, key=lambda e: (e[0], ORDER.index(e[1]), e[2])):
    arrow = "-.->" if key == "relates-to" else "-->"
    print(f"    A{src:03d} {arrow}|{LABEL[key]}| A{dst:03d}")
superseded = [f"A{n:03d}" for n, s in statuses.items() if s == "Superseded"]
print("    classDef superseded fill:#eeeeee,stroke:#999999,color:#666666,stroke-dasharray: 4 3")
print("    classDef accepted fill:#e8f4ea,stroke:#2e7d32,color:#1b3d1f")
accepted = [f"A{n:03d}" for n, s in statuses.items() if s == "Accepted"]
print(f"    class {','.join(accepted)} accepted")
print(f"    class {','.join(superseded)} superseded")
print("```")
print(f"\n<!-- {len(edges)} pares -->")
