"""Fase 1: inventário do projeto (arquivos, linhas, manifestos, dependências e tabelas). Somente leitura."""
import argparse
import json
import os
import re

from common import read_lines, relative, setup_output, source_files, walk_files

MANIFESTS = {
    "requirements.txt", "pyproject.toml", "Pipfile", "package.json", "package-lock.json",
    "pom.xml", "build.gradle", "go.mod", "composer.json", "Gemfile",
}
TABLE_PATTERNS = [
    re.compile(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"\[]?(\w+)", re.I),
    re.compile(r"__tablename__\s*=\s*['\"](\w+)['\"]"),
    re.compile(r"mongoose\.model\(\s*['\"](\w+)['\"]"),
]
ROUTE_PATTERNS = [
    re.compile(r"@\w+\.(?:route|get|post|put|patch|delete)\(\s*['\"]"),
    re.compile(r"\.add_url_rule\("),
    re.compile(r"\b(?:app|router)\.(?:get|post|put|patch|delete)\(\s*['\"`]/"),
    re.compile(r"@(?:Get|Post|Put|Patch|Delete)(?:Mapping)?\("),
]


def dependencies(path):
    name = os.path.basename(path)
    if name == "requirements.txt":
        return [line.strip() for line in read_lines(path) if line.strip() and not line.startswith("#")]
    if name == "package.json":
        try:
            data = json.loads("\n".join(read_lines(path)))
        except ValueError:
            return []
        merged = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
        return [f"{key}@{value}" for key, value in merged.items()]
    return []


def locked_versions(path, direct):
    """Versões resolvidas no package-lock para as dependências diretas."""
    try:
        packages = json.loads("\n".join(read_lines(path))).get("packages", {})
    except ValueError:
        return {}
    names = [item.rsplit("@", 1)[0] for item in direct]
    return {n: packages[f"node_modules/{n}"]["version"] for n in names if f"node_modules/{n}" in packages}


def collect(root):
    files, tables, routes, languages = [], [], [], {}
    for path, language in source_files(root):
        lines = read_lines(path)
        rel = relative(path, root)
        files.append({"path": rel, "language": language, "lines": len(lines)})
        languages[language] = languages.get(language, 0) + 1
        for number, line in enumerate(lines, 1):
            for pattern in TABLE_PATTERNS:
                tables += [{"name": name, "at": f"{rel}:{number}"} for name in pattern.findall(line)]
            if any(pattern.search(line) for pattern in ROUTE_PATTERNS):
                routes.append(f"{rel}:{number}: {line.strip()}")
    manifests = {}
    for path in walk_files(root):
        if os.path.basename(path) in MANIFESTS:
            manifests[relative(path, root)] = dependencies(path)
    for rel in list(manifests):
        if rel.endswith("package-lock.json"):
            direct = manifests.get(rel.replace("package-lock.json", "package.json"), [])
            manifests[rel] = locked_versions(os.path.join(root, rel), direct)
    return {
        "root": os.path.basename(os.path.abspath(root)),
        "languages": languages,
        "source_files": len(files),
        "empty_or_trivial_files": sum(1 for f in files if f["lines"] <= 1),
        "total_lines": sum(f["lines"] for f in files),
        "files": files,
        "manifests": manifests,
        "tables": tables,
        "route_declarations": routes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    setup_output()
    print(json.dumps(collect(parser.parse_args().root), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
