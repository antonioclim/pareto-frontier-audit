"""Verify the distribution or the recorded deterministic outputs."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parent
CACHE_DIRS = {'.git', '.venv', '.numba_cache', '__pycache__', '.pytest_cache'}


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read_manifest(path):
    entries = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        match = re.fullmatch(r'([0-9a-f]{64})  (.+)', line)
        if match is None:
            raise ValueError(f'Malformed manifest line in {path.name}: {line!r}')
        expected, rel = match.groups()
        q = PurePosixPath(rel)
        if (q.is_absolute() or '..' in q.parts or ':' in rel or '\\' in rel
                or not q.parts or q.as_posix() != rel or rel in entries):
            raise ValueError(f'Invalid or duplicate manifest path: {rel}')
        entries[rel] = expected
    if not entries:
        raise ValueError(f'Empty manifest: {path.name}')
    return entries


def check(root, outputs=False, numeric_only=False):
    manifest = root / ('EXPECTED_DETERMINISTIC_SHA256.txt' if outputs else 'SHA256SUMS.txt')
    entries = read_manifest(manifest)
    count = 0
    for rel, expected in entries.items():
        if numeric_only and rel.startswith('figures/'):
            continue
        path = root / rel
        if not path.is_file() or any(p.is_symlink() for p in [path, *path.parents] if p != root and p.is_relative_to(root)):
            raise ValueError(f'Missing or symbolic-link file: {rel}')
        if sha256(path) != expected:
            raise ValueError(f'Checksum mismatch: {rel}')
        count += 1
    if not outputs:
        actual = set()
        for path in root.rglob('*'):
            rel = path.relative_to(root)
            if any(part in CACHE_DIRS for part in rel.parts):
                continue
            if path.is_symlink():
                raise ValueError(f'Unexpected symbolic link: {rel.as_posix()}')
            if path.is_file() and rel.as_posix() != manifest.name:
                actual.add(rel.as_posix())
        extra = actual - set(entries)
        if extra:
            raise ValueError('Unexpected files: ' + ', '.join(sorted(extra)))
    return count, manifest.name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--outputs', action='store_true')
    parser.add_argument('--numeric-only', action='store_true', help='With --outputs, skip renderer-dependent figure bytes.')
    args = parser.parse_args()
    if args.numeric_only and not args.outputs:
        parser.error('--numeric-only requires --outputs')
    try:
        count, name = check(ROOT, args.outputs, args.numeric_only)
    except (OSError, ValueError) as exc:
        raise SystemExit(f'FAIL: {exc}') from exc
    print(f'PASS: {count} files ({name})')


if __name__ == '__main__':
    main()
