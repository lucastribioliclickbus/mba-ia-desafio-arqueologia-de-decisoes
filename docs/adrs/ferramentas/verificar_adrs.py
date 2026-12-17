import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
ADR_DIR = REPO / "docs" / "adrs"
STATUSES = {"Proposed", "Accepted", "Rejected", "Deprecated", "Superseded"}
INVERSE = {
    "supersedes": "superseded-by",
    "superseded-by": "supersedes",
    "amends": "amended-by",
    "amended-by": "amends",
    "depends-on": None,
    "relates-to": None,
}
SECTIONS = [
    "## Contexto e problema",
    "## Opções consideradas",
    "## Decisão",
    "## Consequências",
    "### Positivas",
    "### Negativas",
    "## Evidências",
]
NAME_RE = re.compile(r"^ADR-(\d{3})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
HASH_RE = re.compile(r"`([0-9a-f]{7,40})`")
TICK_RE = re.compile(r"`([^`\n]+)`")
EXTENSION_RE = re.compile(r"\.(php|md|yml|yaml|json|sql|sh|conf|ini|puml|lock|xml|example|dist)$")
BODY_REL_RE = re.compile(
    r"^\s+- (supersedes|superseded by|amends|amended by|depends on|relates to) \[ADR-(\d{3})\]\((ADR-\d{3}-[^)]+)\)",
    re.M,
)


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)


def path_exists(path):
    path = path.rstrip("/")
    if (REPO / path).exists() and git("ls-files", "--error-unmatch", path).returncode == 0:
        return True
    result = git("log", "main", "--oneline", "--", path)
    return result.returncode == 0 and result.stdout.strip() != ""


def cited_paths(text):
    found = set()
    for token in TICK_RE.findall(text):
        token = token.strip()
        if " " in token or token.startswith("/") or "{" in token or "::" in token:
            continue
        if ("/" in token or EXTENSION_RE.search(token)) and re.fullmatch(r"[A-Za-z0-9_./\-]+", token):
            found.add(token)
    for link in re.findall(r"\]\((\.\./[^)#]+)", text):
        found.add("docs/" + link.removeprefix("../"))
    return found


def front_matter(text):
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    meta = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip().strip('"')
    return meta


def main():
    errors = []
    adrs = {}
    for path in sorted(ADR_DIR.glob("ADR-*.md")):
        match = NAME_RE.match(path.name)
        if not match:
            errors.append(f"nome fora do padrão: {path.name}")
            continue
        text = path.read_text()
        meta = front_matter(text)
        if meta is None:
            errors.append(f"{path.name}: sem front matter")
            continue
        adrs[int(match.group(1))] = (path.name, text, meta)

    numbers = sorted(adrs)
    if numbers != list(range(1, len(numbers) + 1)):
        errors.append(f"numeração com buraco: {numbers}")
    if not 8 <= len(numbers) <= 16:
        errors.append(f"quantidade fora da faixa 8-16: {len(numbers)}")

    previous_date = ""
    relations = []
    for number in numbers:
        name, text, meta = adrs[number]
        status, date = meta.get("status"), meta.get("date", "")
        if status not in STATUSES:
            errors.append(f"{name}: status inválido {status!r}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
            errors.append(f"{name}: data inválida {date!r}")
        if date < previous_date:
            errors.append(f"{name}: data {date} anterior à da ADR anterior ({previous_date})")
        previous_date = date
        if f"**Status:** {status}" not in text or f"**Data:** {date}" not in text:
            errors.append(f"{name}: status ou data do corpo diferente do front matter")
        errors += [f"{name}: falta a seção {s}" for s in SECTIONS if s not in text]
        if (status == "Superseded") != ("superseded-by" in meta):
            errors.append(f"{name}: status {status} incoerente com superseded-by")

        hashes = set(HASH_RE.findall(text))
        if not hashes:
            errors.append(f"{name}: nenhum hash citado")
        errors += [f"{name}: hash inexistente {h}" for h in sorted(hashes) if git("cat-file", "-e", h).returncode != 0]
        paths = cited_paths(text)
        if not paths:
            errors.append(f"{name}: nenhum caminho citado")
        errors += [f"{name}: caminho não encontrado {p}" for p in sorted(paths) if not path_exists(p)]

        commit_dates = {git("show", "-s", "--format=%ad", "--date=short", h).stdout.strip() for h in hashes}
        body = text.split("\n---\n", 1)[-1]
        if date not in commit_dates and body.count(date) < 2:
            errors.append(f"{name}: data {date} não aparece em commit citado nem em rastro citado no corpo")

        declared = {
            (key, int(target))
            for key in INVERSE
            for target in re.findall(r"ADR-(\d{3})", meta.get(key, ""))
        }
        linked = {(kind.replace(" ", "-"), int(target)) for kind, target, _ in BODY_REL_RE.findall(text)}
        if declared != linked:
            errors.append(f"{name}: relações do front matter {sorted(declared)} diferentes das do corpo {sorted(linked)}")
        for _, _, link in BODY_REL_RE.findall(text):
            if not (ADR_DIR / link).exists():
                errors.append(f"{name}: link de relação quebrado {link}")
        for key, target in declared:
            relations.append((number, key, target))
            inverse = INVERSE[key]
            if inverse and f"ADR-{number:03d}" not in adrs.get(target, ("", "", {}))[2].get(inverse, ""):
                errors.append(f"{name}: {key} ADR-{target:03d} sem {inverse} recíproco")

    index = (ADR_DIR / "README.md").read_text()
    mermaid = re.search(r"```mermaid\n(.*?)```", index, re.S).group(1)
    arrows = set(re.findall(r"A(\d{3}) -\.?->\|[a-z ]+\| A(\d{3})", mermaid))
    pairs = {frozenset((f"{a:03d}", f"{b:03d}")) for a, _, b in relations}
    drawn = {frozenset(arrow) for arrow in arrows}
    errors += [f"índice: relação sem seta no Mermaid {sorted(p)}" for p in pairs - drawn]
    errors += [f"índice: seta sem relação declarada {sorted(p)}" for p in drawn - pairs]
    errors += [f"índice: ADR-{n:03d} ausente da linha do tempo" for n in numbers if adrs[n][0] not in index]

    print(f"{len(numbers)} ADRs, {len(relations)} relações declaradas, {len(pairs)} pares, {len(arrows)} setas")
    if errors:
        print("ERROS:")
        print("\n".join(f" - {e}" for e in errors))
        sys.exit(1)
    print("OK")


main()
