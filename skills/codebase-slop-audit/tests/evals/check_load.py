"""Malformed findings produce record diagnostics instead of tracebacks."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

script = Path(__file__).parents[1] / 'scripts/tally.py'
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    (root/'sample.txt').write_text('one\ntwo\n')
    base = dict(type='dead-code', file='sample.txt', start=1, end=2,
                risk='low', verdict='removable')
    invalid = []
    for value in [None, '', 1, [], {}]:
        invalid.append({**base, 'type': value})
    missing = dict(base)
    del missing['type']
    invalid.append(missing)
    for key in ['start', 'end']:
        for value in [1.5, True, False]:
            invalid.append({**base, key: value})
    for entry in [base, *invalid]:
        path = root/'findings.jsonl'
        path.write_text(json.dumps(entry)+'\n')
        result = subprocess.run([sys.executable, '-B', str(script), str(path), '--repo', str(root)],
                                capture_output=True, text=True)
        if entry is base:
            assert result.returncode == 0, result
            assert 'counted once: 2' in result.stdout
        else:
            assert result.returncode != 0, result
            assert f'{path}:1:' in result.stderr, result.stderr
            assert 'Traceback' not in result.stderr
print('Finding validation regression passed.')
