"""Funções compartilhadas pelos scripts da skill refactor-arch (somente biblioteca padrão)."""
import os
import sys

IGNORED_DIRS = {
    ".git", ".claude", "node_modules", "vendor", "venv", ".venv", "env", "__pycache__",
    "dist", "build", "target", "bin", "obj", "coverage", ".idea", ".vscode", "instance",
}

SOURCE_EXTENSIONS = {
    ".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".ts": "TypeScript", ".java": "Java", ".kt": "Kotlin", ".cs": "C#", ".go": "Go",
    ".php": "PHP", ".rb": "Ruby",
}


def setup_output():
    """Evita UnicodeEncodeError em consoles que não usam UTF-8."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def walk_files(root):
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS)
        for name in sorted(files):
            yield os.path.join(current, name)


def source_files(root):
    for path in walk_files(root):
        language = SOURCE_EXTENSIONS.get(os.path.splitext(path)[1].lower())
        if language:
            yield path, language


def read_lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read().splitlines()
    except OSError:
        return []


def relative(path, root):
    return os.path.relpath(path, root).replace(os.sep, "/")
