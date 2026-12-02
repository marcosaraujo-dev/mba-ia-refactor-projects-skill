"""Fase 2: valida a estrutura do relatório de auditoria e se os arquivos e linhas citados existem."""
import argparse
import os
import re
import sys

from common import read_lines, setup_output

SEVERITIES = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
SECTIONS = ["# ARCHITECTURE AUDIT REPORT", "## Project Analysis", "## Summary", "## Findings",
            "## Deprecated APIs", "## Phase 3 Plan", "## Contract Changes"]
FIELDS = ["File:", "Description:", "Impact:", "Recommendation:"]
MINIMUM_FINDINGS = 5


def parse_findings(text):
    blocks = re.split(r"(?m)^### ", text)[1:]
    findings = []
    for block in blocks:
        header = re.match(r"\[(\w+)\]\s*(.+)", block)
        if header:
            findings.append((header.group(1), header.group(2).strip(), re.split(r"(?m)^## ", block)[0]))
    return findings


def check_location(value, root):
    errors = []
    for group in value.split(";"):
        match = re.match(r"\s*`?([^:`]+?):\s*([\d\s,\-–]+)`?\s*$", group)
        if not match:
            errors.append(f"formato inválido de File: '{group.strip()}' (use caminho:linha[-linha][, ...])")
            continue
        path = os.path.join(root, match.group(1).strip())
        if not os.path.isfile(path):
            errors.append(f"arquivo inexistente: {match.group(1)}")
            continue
        total = len(read_lines(path))
        for span in match.group(2).replace("–", "-").split(","):
            numbers = [int(n) for n in re.findall(r"\d+", span)]
            if not numbers or numbers[0] < 1 or numbers[-1] > total or numbers != sorted(numbers):
                errors.append(f"linhas fora do arquivo {match.group(1)} ({total} linhas): {span.strip()}")
    return errors


def validate(text, root):
    errors = []
    positions = [text.find(section) for section in SECTIONS]
    errors += [f"seção ausente: {s}" for s, p in zip(SECTIONS, positions) if p < 0]
    present = [p for p in positions if p >= 0]
    if present != sorted(present):
        errors.append("seções fora da ordem do template")
    findings = parse_findings(text)
    if len(findings) < MINIMUM_FINDINGS:
        errors.append(f"menos de {MINIMUM_FINDINGS} findings")
    unknown = [s for s, _, _ in findings if s not in SEVERITIES]
    if unknown:
        errors.append(f"severidade desconhecida: {unknown}")
    order = [SEVERITIES.index(s) for s, _, _ in findings if s in SEVERITIES]
    if order != sorted(order):
        errors.append("findings fora da ordem CRITICAL > HIGH > MEDIUM > LOW")
    if findings and not any(s in ("CRITICAL", "HIGH") for s, _, _ in findings):
        print("aviso: nenhum finding CRITICAL ou HIGH; confirme se a análise está completa")
    for severity, title, block in findings:
        for field in FIELDS:
            if not re.search(rf"(?m)^{field}", block):
                errors.append(f"[{severity}] {title}: campo ausente {field}")
        location = re.search(r"(?m)^File:\s*(.+)$", block)
        if location:
            errors += [f"[{severity}] {title}: {e}" for e in check_location(location.group(1), root)]
    counts = {s: sum(1 for f in findings if f[0] == s) for s in SEVERITIES}
    expected = " | ".join(f"{s}: {counts[s]}" for s in SEVERITIES)
    if expected not in text:
        errors.append(f"Summary não confere; esperado '{expected}'")
    if f"Total: {len(findings)} findings" not in text:
        errors.append(f"rodapé não confere; esperado 'Total: {len(findings)} findings'")
    return errors, expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report")
    parser.add_argument("--root", default=".", help="raiz do projeto auditado")
    args = parser.parse_args()
    setup_output()
    with open(args.report, encoding="utf-8") as handle:
        errors, counts = validate(handle.read(), args.root)
    if errors:
        print("\n".join(f"ERRO: {e}" for e in errors))
        sys.exit(1)
    print(f"relatório válido ({counts})")


if __name__ == "__main__":
    main()
