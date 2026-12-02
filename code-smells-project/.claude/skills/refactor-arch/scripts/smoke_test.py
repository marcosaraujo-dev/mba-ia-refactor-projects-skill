"""Fase 3: sobe a aplicação numa cópia temporária, executa o manifesto e captura ou compara as respostas."""
import argparse
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

from common import setup_output

COPY_IGNORE = shutil.ignore_patterns(".git", ".claude", "__pycache__", "*.db", "*.sqlite", "*.sqlite3",
                                     "instance", ".venv", "venv")
BOOT_TIMEOUT_SECONDS = 90
REQUEST_TIMEOUT_SECONDS = 20


def shape(value, removed=()):
    """Formato do corpo: chaves e tipos, sem os valores."""
    if isinstance(value, dict):
        return {k: shape(v, removed) for k, v in sorted(value.items()) if k not in removed}
    if isinstance(value, list):
        return [shape(value[0], removed)] if value else []
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    return type(value).__name__


def port_in_use(host, port):
    with socket.socket() as probe:
        probe.settimeout(1)
        return probe.connect_ex((host, port)) == 0


def stop(process):
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)
    else:
        os.killpg(process.pid, signal.SIGTERM)
    process.wait(timeout=30)


def send(base_url, item):
    body = item.get("body")
    data = item["raw_body"].encode() if "raw_body" in item else (
        json.dumps(body).encode() if body is not None else None)
    headers = {"Content-Type": "application/json"}
    headers.update({k: os.path.expandvars(v) for k, v in item.get("headers", {}).items()})
    request = urllib.request.Request(base_url + item["path"], data=data, headers=headers, method=item["method"])
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            status, raw = response.status, response.read()
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read()
    except OSError as error:
        return {"status": None, "body": f"sem resposta: {error}"}
    text = raw.decode("utf-8", "replace")
    try:
        return {"status": status, "body": json.loads(text)}
    except ValueError:
        return {"status": status, "body": text[:500]}


def run(manifest, args):
    url = urllib.parse.urlparse(manifest["base_url"])
    if port_in_use(url.hostname, url.port):
        sys.exit(f"porta {url.port} já está em uso; encerre o processo antes de testar")
    environment = {**os.environ, "PYTHONUTF8": "1"}
    environment.update(dict(pair.split("=", 1) for pair in args.env))
    os.environ.update(environment)
    workspace = tempfile.mkdtemp(prefix="refactor-arch-")
    copy = os.path.join(workspace, "project")
    shutil.copytree(os.path.abspath(args.project), copy, ignore=COPY_IGNORE)
    log_path = os.path.join(workspace, "boot.log")
    if args.setup:
        subprocess.run(args.setup, shell=True, cwd=copy, env=environment, check=True)
    with open(log_path, "w", encoding="utf-8") as log:
        process = subprocess.Popen(args.start, shell=True, cwd=copy, env=environment, stdout=log,
                                   stderr=subprocess.STDOUT, start_new_session=os.name != "nt")
        try:
            deadline = time.time() + BOOT_TIMEOUT_SECONDS
            while not port_in_use(url.hostname, url.port):
                if process.poll() is not None or time.time() > deadline:
                    log.flush()
                    with open(log_path, encoding="utf-8", errors="replace") as failed:
                        sys.exit("a aplicação não subiu:\n" + failed.read()[-3000:])
                time.sleep(0.5)
            time.sleep(1)
            results = [{"name": item["name"], **send(manifest["base_url"], item)} for item in manifest["requests"]]
        finally:
            if process.poll() is None:
                stop(process)
    print(f"log de boot: {log_path}")
    return results


def difference(item, before, after):
    if "expect_status" in item:
        if after["status"] != item["expect_status"]:
            return f"status {after['status']}, esperado {item['expect_status']}"
        return None
    if after["status"] != before["status"]:
        return f"status {before['status']} -> {after['status']}: {str(after['body'])[:200]}"
    if item.get("ignore_body"):
        return None
    removed = tuple(item.get("removed_keys", []))
    old, new = shape(before["body"], removed), shape(after["body"], removed)
    if old != new:
        return f"formato do corpo mudou\n    antes:  {json.dumps(old)[:300]}\n    depois: {json.dumps(new)[:300]}"
    return None


def compare(manifest, baseline, results):
    previous = {entry["name"]: entry for entry in baseline}
    failures = 0
    for item, after in zip(manifest["requests"], results):
        before = previous.get(item["name"])
        problem = difference(item, before, after) if before else "sem linha de base"
        if "expect_status" in item and not item.get("reason"):
            problem = problem or "expect_status exige 'reason'"
        intended = "expect_status" in item or "removed_keys" in item or item.get("ignore_body")
        label = "FALHA" if problem else ("MUDANÇA" if intended else "OK")
        failures += bool(problem)
        print(f"{label:8} {after['status']} {item['method']} {item['path']}  ({item['name']})")
        if problem or intended:
            print(f"    {problem or item.get('reason', 'sem motivo declarado')}")
    print(f"-- {len(results) - failures}/{len(results)} conforme esperado")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["capture", "compare"])
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--project", default=".")
    parser.add_argument("--start", required=True, help="comando de boot")
    parser.add_argument("--setup", help="preparação antes do boot (seed, migrations)")
    parser.add_argument("--env", action="append", default=[], metavar="NOME=VALOR")
    parser.add_argument("--out", help="arquivo de saída (capture)")
    parser.add_argument("--baseline", help="linha de base (compare)")
    args = parser.parse_args()
    setup_output()
    with open(args.manifest, encoding="utf-8") as handle:
        manifest = json.load(handle)
    names = [item["name"] for item in manifest["requests"]]
    if len(names) != len(set(names)):
        sys.exit("o manifesto tem nomes repetidos")
    if args.mode == "capture" and not args.out or args.mode == "compare" and not args.baseline:
        parser.error("capture exige --out; compare exige --baseline")
    results = run(manifest, args)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(results, handle, ensure_ascii=False, indent=1)
    if args.mode == "capture":
        for item, result in zip(manifest["requests"], results):
            print(f"{result['status']} {item['method']} {item['path']}  ({item['name']})")
        sys.exit(any(result["status"] is None for result in results))
    with open(args.baseline, encoding="utf-8") as handle:
        sys.exit(bool(compare(manifest, json.load(handle), results)))


if __name__ == "__main__":
    main()
