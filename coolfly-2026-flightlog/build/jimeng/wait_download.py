"""Wait for submitted Jimeng jobs and download results.

python3 wait_download.py <submit.jsonl> <out_dir>
"""
import json, subprocess, sys, os, threading
DL_LOCK = threading.Lock()
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PID = 'eca06a15-039e-4398-b0f5-d4b9c08ed972'
CLI = os.path.expanduser('~/.local/bin/dreamina-canvas')
sub_file, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)
jobs = []
for line in sub_file.read_text().splitlines():
    d = json.loads(line)
    sub = ((d['resp'] or {}).get('data') or {}).get('submission') or {}
    if sub.get('submitId'):
        jobs.append((d['key'], sub['submitId']))

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return json.loads(p.stdout)
    except Exception:
        return {'ok': False, 'raw': p.stdout[-500:], 'stderr': p.stderr[-500:], 'exit': p.returncode}

def one(job):
    key, sid = job
    r = run([CLI, 'operation', 'wait', sid, '--project-id', PID, '--format', 'json'])
    ids = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('resourceId',) and isinstance(v, str):
                    ids.append(v)
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(r.get('data'))
    ids = list(dict.fromkeys(ids))
    files = []
    for i, rid in enumerate(ids):
        f = out_dir / f'{key}{"" if len(ids) == 1 else "_" + str(i)}.png'
        ok = False
        for _ in range(5):  # large PNG downloads time out now and then
            with DL_LOCK:
                d = run([CLI, 'resource', 'download', rid, '--project-id', PID, '--output', str(f), '--format', 'json'])
            if d.get('ok'):
                ok = True
                break
        files.append((str(f), ok))
    return key, r.get('ok'), (r.get('data') or {}).get('status') or (r.get('error')), ids, files

with ThreadPoolExecutor(8) as ex:
    for res in ex.map(one, jobs):
        print(json.dumps(res, ensure_ascii=False))
