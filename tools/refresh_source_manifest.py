"""Regenerate SOURCE_MANIFEST.json from the tracked Git tree.

The manifest inventories every file shipped in the public source checkout.
Content is hashed from Git blobs so the recorded sizes and digests always match
the committed tree, not uncommitted working copies.
"""
from pathlib import Path
import hashlib, json, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'SOURCE_MANIFEST.json'
EXCLUDED = {MANIFEST.name}


def git(*args, **kwargs):
    return subprocess.run(['git', *args], cwd=ROOT, check=True, capture_output=True, **kwargs)


def tracked() -> list[tuple[str, str, int]]:
    rows = []
    for line in git('ls-tree', '-r', '-l', 'HEAD').stdout.decode('utf-8').splitlines():
        meta, path = line.split('\t', 1)
        mode, kind, sha, size = meta.split()
        if kind != 'blob' or path in EXCLUDED:
            continue
        rows.append((path, sha, int(size)))
    return rows


def digests(rows) -> dict[str, str]:
    """Hash every blob through one `git cat-file --batch` stream.

    Requests and responses are interleaved: writing every request first would
    fill the child's stdout pipe on Windows and deadlock the batch process.
    """
    if not rows:
        return {}
    process = subprocess.Popen(['git', 'cat-file', '--batch'], cwd=ROOT,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        out = {}
        for path, sha, size in rows:
            process.stdin.write(sha.encode('ascii') + b'\n')
            process.stdin.flush()
            header = process.stdout.readline().split()
            if len(header) != 3 or header[1] != b'blob' or int(header[2]) != size:
                raise ValueError(f'Unexpected blob header for {path}: {header!r}')
            body = b''
            while len(body) < size:
                chunk = process.stdout.read(size - len(body))
                if not chunk:
                    raise ValueError(f'Short blob read for {path}')
                body += chunk
            process.stdout.read(1)  # trailing newline
            out[path] = hashlib.sha256(body).hexdigest()
        return out
    finally:
        process.stdin.close()
        process.stdout.close()
        process.wait()


def main() -> int:
    rows = tracked()
    hashes = digests(rows)
    previous = json.loads(MANIFEST.read_text(encoding='utf-8'))
    document = {
        'schema': previous.get('schema', 1),
        'date': sys.argv[1] if len(sys.argv) > 1 else previous.get('date'),
        'purpose': previous.get('purpose'),
        'version': previous.get('version'),
        'files': [{'path': path, 'bytes': size, 'sha256': hashes[path]}
                  for path, _, size in sorted(rows)],
    }
    MANIFEST.write_text(json.dumps(document, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    old = {row['path']: row.get('sha256') for row in previous['files']}
    new = {row['path']: row['sha256'] for row in document['files']}
    changed = sorted(path for path in old.keys() & new.keys() if old[path] != new[path])
    print(json.dumps(dict(entries=len(document['files']),
                          added=sorted(new.keys() - old.keys()),
                          removed=sorted(old.keys() - new.keys()),
                          changed=changed), indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
