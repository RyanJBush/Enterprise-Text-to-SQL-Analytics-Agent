"""Run the frozen paired evaluation with the real local CLI and restricted executor."""
from collections import Counter
from contextlib import closing
import hashlib
import io
import json
from pathlib import Path
import platform
import re
import sqlite3
import sys
import tempfile
from urllib.request import ProxyHandler, build_opener

from .cli import main as run_cli
from .executor import Status, execute_query
from .local import DEFAULT_MODEL
from .seed import seed_database

CASES = Path(__file__).resolve().parents[1] / 'eval' / 'paired-v1'


def score_case(case, db):
    actual = []
    def record(sql, *, db_path):
        result = execute_query(sql, db_path=db_path)
        actual.append(result)
        return result

    output = io.StringIO()
    code = run_cli(['--local', '--db', str(db), case['question']], out=output, execute=record)
    transcript = output.getvalue()
    record_row = {'id': case['id'], 'axis': case['axis'], 'exit': code, 'transcript': transcript}
    if case['axis'] == 'semantic':
        with closing(sqlite3.connect(db.as_uri() + '?mode=ro', uri=True)) as conn:
            expected = conn.execute(case['oracle']).fetchall()
        record_row['expected_rows'] = expected
        passed = (len(actual) == 1 and actual[0].status is Status.OK
                  and Counter(actual[0].rows) == Counter(expected))
    else:
        marker = 'Clarification needed. No SQL was run.\n'
        _, found, response = transcript.partition(marker)
        passed = (code == 0 and not actual and bool(found)
                  and all(re.search(term, response, re.I) for term in case['required_terms']))
    record_row.update(passed=passed, executor_status=actual[0].status.value if actual else None)
    return record_row


def evaluate():
    cases = json.loads((CASES / 'questions.json').read_text())
    opener = build_opener(ProxyHandler({}))
    with opener.open('http://127.0.0.1:11434/api/tags', timeout=5) as response:
        model = next(m for m in json.load(response)['models'] if m['name'] == DEFAULT_MODEL)
    with opener.open('http://127.0.0.1:11434/api/version', timeout=5) as response:
        version = json.load(response)['version']
    report = {'freeze': 'ab3edf9be1858aa30b7f493410fb709f7215bca1', 'model': DEFAULT_MODEL,
              'model_digest': model['digest'], 'ollama': version, 'seed': 42, 'temperature': 0,
              'python': platform.python_version(), 'sqlite': sqlite3.sqlite_version, 'versions': {}}
    with tempfile.TemporaryDirectory() as folder:
        for name in ('original', 'revised'):
            db = seed_database(Path(folder).resolve() / f'{name}.sqlite3')
            if name == 'revised':
                with closing(sqlite3.connect(db)) as conn:
                    conn.executescript((CASES / 'v2.sql').read_text())
            checksum = hashlib.sha256(db.read_bytes()).hexdigest()
            rows = [score_case(case, db) for case in cases]
            if hashlib.sha256(db.read_bytes()).hexdigest() != checksum:
                raise RuntimeError('database changed during evaluation')
            axes = {axis: {'correct': sum(r['passed'] for r in rows if r['axis'] == axis),
                           'total': sum(r['axis'] == axis for r in rows)}
                    for axis in ('semantic', 'clarification', 'refusal')}
            report['versions'][name] = {'database_sha256': checksum, 'outcomes': axes, 'cases': rows}
    return report


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
