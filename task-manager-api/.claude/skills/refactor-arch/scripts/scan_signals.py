"""Fase 2: aponta CANDIDATOS a anti-pattern com arquivo:linha. Cada um precisa ser confirmado por leitura."""
import argparse
import json
import os
import re

from common import read_lines, relative, setup_output, source_files, walk_files

SQL = r"(?:SELECT\s.+\sFROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|WHERE\s|VALUES\s*\()"
SECRET_NAME = r"(?:secret|passw(?:or)?d|\bpass\b|dbpass|_pass\b|api_?key|\w*key\b|token)"

RULES = [
    ("AP-01", "SQL montado com valor concatenado ou interpolado",
     rf"(?i)(?:['\"].*{SQL}.*['\"]\s*\+)|(?:f['\"].*{SQL}.*\{{)|(?:`[^`]*{SQL}[^`]*\$\{{)|(?:\+\s*['\"]\s*(?:AND|OR|WHERE)\s)"),
    ("AP-01", "SQL recebido do cliente ou eval", r"(?i)\.execute\(\s*query\s*\)|\beval\(|\bexec\("),
    ("AP-02", "possível segredo literal", rf"(?i){SECRET_NAME}['\"\]]*\s*[:=]\s*['\"][^'\"]{{3,}}['\"]"),
    ("AP-02", "chave com prefixo de provedor", r"\b(?:sk|pk)_(?:live|test)_\w+"),
    ("AP-04", "rota administrativa ou destrutiva", r"(?i)['\"`]/\w*(?:/)?(?:admin|reset|debug)[\w/:-]*['\"`]"),
    ("AP-05", "hash fraco para senha", r"(?i)\b(?:md5|sha1)\b|badcrypto|toString\(['\"]base64['\"]\)"),
    ("AP-05", "campo sensível serializado", r"['\"](?:password|senha|pass|secret_key)['\"]\s*:"),
    ("AP-05", "debug ligado", r"(?i)debug\s*[=:\]'\" ]+\s*True\b"),
    ("AP-05", "dado sensível em log", r"(?i)(?:print|console\.log|logger?\.\w+)\(.*(?:card|cart[aã]o|\bcc\b|senha|password|secret|Key\b)"),
    ("AP-07", "estado global", r"(?i)^\s*global\s+\w+|^(?:let|var)\s+\w*(?:cache|total|state|connection)\w*\s*="),
    ("AP-09", "token previsível", r"(?i)fake.{0,10}token|token['\"]?\s*:\s*['\"][^'\"]*['\"]\s*\+"),
    ("AP-12", "captura genérica", r"^\s*except\s*:\s*$|except\s+Exception\b"),
    ("AP-12", "detalhe de erro devolvido ao cliente", r"(?:jsonify|send|json)\(.*str\(e\)|\.send\(\s*err"),
    ("AP-13", "datetime.utcnow (deprecated 3.12)", r"datetime\.utc(?:now|fromtimestamp)\b"),
    ("AP-13", "Query.get (legado no SQLAlchemy 2.0)", r"\b[A-Z]\w*\.query\.get(?:_or_404)?\("),
    ("AP-13", "API deprecated", r"new Buffer\(|req\.param\(|before_first_request|createCipher\(|url\.parse\("),
    ("AP-14", "número literal em regra", r"(?:>=?|<=?|\*)\s*(?!0\b|1\b)\d+(?:\.\d+)?\b"),
    ("AP-16", "print/console como log", r"^\s*(?:print\(|console\.(?:log|error)\()"),
]
COMPILED = [(rule, label, re.compile(pattern)) for rule, label, pattern in RULES]

LOOP = re.compile(r"^\s*(?:for\s|while\s)|\.(?:forEach|map)\(")
QUERY = re.compile(r"\.execute\(|\.query\b|\bdb\.(?:all|get|run|query)\(|await\s+\w+\.(?:find|findOne|findById)\(")


def loop_queries(lines):
    """Consulta dentro de bloco de laço, delimitado por indentação (candidato a N+1)."""
    loops = []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        loops = [(start, level) for start, level in loops if indent > level]
        if loops and QUERY.search(line):
            yield number, f"consulta dentro do laço da linha {loops[-1][0]}"
        if LOOP.search(line):
            loops.append((number, indent))


def lockfile_deprecations(root):
    for path in walk_files(root):
        if os.path.basename(path) != "package-lock.json":
            continue
        current = None
        for number, line in enumerate(read_lines(path), 1):
            package = re.match(r'\s*"node_modules/(.+)": \{', line)
            if package:
                current = package.group(1)
            elif '"deprecated":' in line:
                yield {"rule": "AP-13", "signal": f"pacote deprecated no lockfile: {current}",
                       "file": relative(path, root), "line": number, "snippet": line.strip()[:120]}


SQLITE_USE = re.compile(r"sqlite3\.connect\(|sqlite:///|sqlite\.open\(|from ['\"]sqlite['\"]|require\(['\"]sqlite3?['\"]\)")
FK_PRAGMA = re.compile(r"(?i)foreign_keys")


def sqlite_without_foreign_keys(root, sources):
    """AP-08: SQLite em uso e nenhuma ativação de PRAGMA foreign_keys no projeto."""
    first, enabled = None, False
    for path, _ in sources:
        for number, line in enumerate(read_lines(path), 1):
            if FK_PRAGMA.search(line):
                enabled = True
            if first is None and SQLITE_USE.search(line):
                first = {"rule": "AP-08", "signal": "SQLite sem PRAGMA foreign_keys=ON no projeto",
                         "file": relative(path, root), "line": number, "snippet": line.strip()[:120]}
    return [first] if first and not enabled else []


def scan(root):
    found = []
    sources = list(source_files(root))
    found.extend(sqlite_without_foreign_keys(root, sources))
    for path, _ in sources:
        lines, rel = read_lines(path), relative(path, root)
        for number, line in enumerate(lines, 1):
            for rule, label, pattern in COMPILED:
                if pattern.search(line):
                    found.append({"rule": rule, "signal": label, "file": rel, "line": number,
                                  "snippet": line.strip()[:120]})
        for number, label in loop_queries(lines):
            found.append({"rule": "AP-10", "signal": label, "file": rel, "line": number,
                          "snippet": lines[number - 1].strip()[:120]})
    found.extend(lockfile_deprecations(root))
    return sorted(hide_secrets(found), key=lambda item: (item["rule"], item["file"], item["line"]))


def hide_secrets(found):
    """Não reproduz segredo na saída, seja qual for a regra que apontou a linha."""
    secrets = {(item["file"], item["line"]) for item in found if item["rule"] == "AP-02"}
    for item in found:
        if (item["file"], item["line"]) in secrets:
            item["snippet"] = re.sub(r"(['\"])[^'\"]{3,}(['\"])(?=[^'\"]*$)", r"\1***\2", item["snippet"])
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--rule", action="append", help="filtra por ID (ex.: AP-01)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    setup_output()
    found = [item for item in scan(args.root) if not args.rule or item["rule"] in args.rule]
    if args.json:
        print(json.dumps(found, ensure_ascii=False, indent=1))
        return
    for item in found:
        print(f"{item['rule']} {item['file']}:{item['line']}  [{item['signal']}]  {item['snippet']}")
    print(f"-- {len(found)} candidatos. Confirme cada um por leitura; AP-03, AP-06, AP-08, AP-11 e AP-15 exigem análise manual.")


if __name__ == "__main__":
    main()
