from pathlib import Path as P
import json
import re
import subprocess
import sys
import tempfile
import zipfile

dst = P(__file__).resolve().parents[1] / 'skills/skill-builder'

def run(*args, ok=True):
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', *map(str, args)], cwd=dst, capture_output=True, encoding='utf8')
    if (r.returncode == 0) != ok:
        raise RuntimeError(str(args) + r.stdout[-350:] + r.stderr[-350:])

run('-m', 'scripts.quick_validate', dst)
assert all(((dst / x).is_file() for x in re.findall('\\]\\(([^)]+)\\)', (dst / 'SKILL.md').read_text(encoding='utf8')) if not x.startswith('https://')))
with tempfile.TemporaryDirectory() as td:
    t = P(td)
    x = t / 'demo'
    x.mkdir()
    for name, desc, ok in [('wrong', 'Пример', False), ('demo', '""', False), ('demo', 'Демо', True)]:
        (x / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: {desc}\n---\n# Проверка\n', encoding='utf8')
        run('-m', 'scripts.quick_validate', x, ok=ok)
    for f in ['.env', 'rules.local.md', 'evals/case.json', 'references/test.md']:
        file = x / f
        file.parent.mkdir(exist_ok=True)
        file.write_text('test')
    run('-m', 'scripts.package_skill', x, t)
    run('-m', 'scripts.package_skill', x, t, ok=False)
    with zipfile.ZipFile(t / 'demo.skill') as z:
        assert sorted(z.namelist()) == ['demo/SKILL.md', 'demo/references/test.md']
    print('Validation and packaging OK')
    w = t / 'report'
    for name, score in [('with_skill', 1), ('without_skill', 0)]:
        r = w / 'eval-1' / name / 'run-1'
        (r / 'outputs').mkdir(parents=True)
        (r / 'outputs/test.txt').write_text('Проверка', encoding='utf8')
        (r / 'grading.json').write_text(json.dumps(dict(summary=dict(pass_rate=score, passed=score, failed=1 - score, total=1), expectations=[dict(text='check', passed=bool(score), evidence='test')])))
    run('-m', 'scripts.aggregate_benchmark', w, '--skill-name', 'demo')
    data = json.loads((w / 'benchmark.json').read_text(encoding='utf8'))['run_summary']
    assert data['with_skill']['pass_rate']['mean'] == 1 and data['without_skill']['pass_rate']['mean'] == 0
    run('eval-viewer/generate_review.py', w, '--skill-name', 'demo', '--static', t / 'out.html')
    assert (t / 'out.html').stat().st_size > 1000
    run('-m', 'scripts.run_loop', '--help')
    print('Benchmark, HTML and CLI help OK')
