"""Regenerate the numerical experiments and, optionally, the figures."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
ENV = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
           NUMBA_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONUTF8='1',
           PYTHONOPTIMIZE='0', PYTHONHASHSEED='0',
           NUMBA_CACHE_DIR=str(ROOT / '.numba_cache'))


def main():
    if not __debug__:
        raise SystemExit('Run without -O: the validation suite uses assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--numeric-only', action='store_true',
                        help='Regenerate and verify numerical outputs without rendering figures.')
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / 'src'))
    from datasets import cases

    _, actual = cases()
    expected = json.loads((ROOT / 'data/EXPECTED_SOURCE_FINGERPRINTS.json').read_text(encoding='utf-8'))
    if actual != expected:
        raise SystemExit('FAIL: source or encoding fingerprints differ from the recorded inputs')
    scripts = ['tests/verify.py', 'src/benchmark.py', 'src/timing_fair.py',
               'src/extra_checks.py', 'src/real_joint.py', 'src/dense_oracle.py', 'src/report.py']
    for script in scripts:
        command = [sys.executable, str(ROOT / script)]
        if script == 'src/report.py' and args.numeric_only:
            command.append('--numeric-only')
        start = time.perf_counter()
        print('Running', script, flush=True)
        subprocess.run(command, cwd=ROOT, env=ENV, check=True)
        print('Completed', script, round(time.perf_counter() - start, 3), 'seconds', flush=True)
    subprocess.run([sys.executable, str(ROOT / 'verify.py'), '--outputs'] +
                   (['--numeric-only'] if args.numeric_only else []),
                   cwd=ROOT, env=ENV, check=True)


if __name__ == '__main__':
    main()
