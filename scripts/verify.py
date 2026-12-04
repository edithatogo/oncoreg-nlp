"""Small bootstrap-only harness. Not a privacy scanner or a clinical qualification."""
import datetime as dt
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
DENIED = {'data', 'datasets', 'records', 'exports', 'runs', 'artifacts', 'receipts', 'weights', 'models-cache', '.git', '.venv', 'target'}
EXTENSIONS = {'.md', '.json', '.py', '.yaml', '.yml', '.cff', '.toml', '.txt'}
SPECIAL = {'LICENSE', '.gitignore', '.gitmodules', '.python-version', 'Cargo.lock'}


def allowed_entry(mode, path, oid, pin):
    p = PurePosixPath(path)
    if p.is_absolute() or '..' in p.parts or any(x.lower() in DENIED or x.lower().startswith('.env') for x in p.parts):
        return False
    if mode == '160000':
        return path == '.agents/plugins/conductor' and oid == pin
    rust_source = p.suffix == '.rs' and len(p.parts) > 1 and p.parts[0] in {'src', 'tests'}
    return mode in {'100644', '100755'} and (path in SPECIAL or p.suffix.lower() in EXTENSIONS or rust_source)


def validate_dependencies(tracks):
    graph = {t['id']: t['depends_on'] for t in tracks}
    if len(graph) != len(tracks):
        raise ValueError('duplicate track IDs')
    visiting, done = set(), set()

    def visit(node):
        if node in visiting or node not in graph:
            raise ValueError('cyclic or missing dependency')
        if node not in done:
            visiting.add(node)
            for dep in graph[node]:
                visit(dep)
            visiting.remove(node)
            done.add(node)
    for node in graph:
        visit(node)


def validate_candidate_sources(sources):
    if not sources or len({s['id'] for s in sources}) != len(sources):
        raise ValueError('empty or duplicate source register')
    for s in sources:
        if (s['status'], s['rights'], s['clinical_use'], s['redistribution'], s['revision'], s['sha256']) != ('candidate','unverified','not_authorised','not_authorised',None,None):
            raise ValueError('bootstrap source register may only contain unadmitted candidates')


def validate_issue_map(tracks, mapping):
    repository = 'edithatogo/oncoreg-nlp'
    if mapping['repository'] != repository:
        raise ValueError('unexpected issue repository')
    expected = {t['id']: (t['issue'], t['parent_issue'], tuple(t['prs'])) for t in tracks}
    parents = {p['issue']: p['linked_children'] for p in mapping['parents']}
    if len(parents) != len(mapping['parents']):
        raise ValueError('duplicate parent issue')
    actual, seen_issues = {}, set()
    children = {p: [] for p in parents}
    for work in mapping['work_packages']:
        issue, parent, prs = work['issue'], work['parent_issue'], work['prs']
        if type(issue) is not int or issue < 1 or issue in seen_issues:
            raise ValueError('invalid or duplicate work package issue')
        seen_issues.add(issue)
        if work['url'] != f'https://github.com/{repository}/issues/{issue}':
            raise ValueError('wrong issue URL')
        if parent is not None:
            if parent not in parents or parent == issue:
                raise ValueError('invalid parent issue')
            children[parent].append(issue)
        elif issue not in parents:
            raise ValueError('unregistered parent work package')
        if not work['track_ids'] or len(set(prs)) != len(prs):
            raise ValueError('empty work package or duplicate PR')
        for track_id in work['track_ids']:
            if track_id in actual:
                raise ValueError('duplicate issue assignment')
            if track_id not in expected or expected[track_id][:2] != (issue, parent):
                raise ValueError('track issue or parent drift')
            actual[track_id] = (issue, parent, expected[track_id][2])
        linked_prs = {pr for track_id in work['track_ids'] for pr in expected[track_id][2]}
        if set(prs) != linked_prs:
            raise ValueError('work package PR drift')
    if actual != expected or any(sorted(children[p]) != sorted(parents[p]) for p in parents):
        raise ValueError('track or parent checklist coverage drift')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def check_index():
    policy = json.loads((ROOT/'policy/standards.json').read_text())
    gitlinks = 0
    for record in git('ls-files', '--stage', '-z').split(b'\0'):
        if not record:
            continue
        header, path = record.decode('utf-8').split('\t', 1)
        mode, oid, stage = header.split()
        if stage != '0' or not allowed_entry(mode, path, oid, policy['conductor_revision']):
            raise ValueError('unadmitted file type, gitlink or path in index')
        if mode == '160000':
            gitlinks += 1
            continue
        blob = git('cat-file', 'blob', oid)
        if b'\0' in blob:
            raise ValueError('binary content in source index')
        blob.decode('utf-8')
    if gitlinks != 1:
        raise ValueError('expected exactly one Conductor gitlink')


def check_tracks():
    tracks = json.loads((ROOT/'conductor/tracks.json').read_text())['tracks']
    validate_dependencies(tracks)
    validate_issue_map(tracks, json.loads((ROOT/'conductor/issue-map.json').read_text()))
    register = (ROOT/'conductor/tracks.md').read_text()
    for t in tracks:
        p = ROOT/t['path']
        for name in ('index.md','spec.md','plan.md','metadata.json'):
            if not (p/name).is_file():
                raise ValueError('missing track artifact')
        m = json.loads((p/'metadata.json').read_text())
        expected_status = {'planned':'new','in_progress':'in_progress','complete':'complete'}[t['status']]
        if m['track_id'] != t['track_id'] or m['status'] != expected_status:
            raise ValueError('track register and metadata disagree')
        if any(m.get(k) != t.get(k) for k in ('issue', 'parent_issue', 'prs')):
            raise ValueError('track metadata and issue references disagree')
        plan = (p/'plan.md').read_text()
        tasks = re.findall(r'^- \[([ x~])\]', plan, flags=re.M)
        if not tasks or m['progress'] != int(100*tasks.count('x')/len(tasks)):
            raise ValueError('track task completion and progress disagree')
        mark = {'planned':' ','in_progress':'~','complete':'x'}[t['status']]
        if f'- [{mark}] **{t["id"]}**' not in register:
            raise ValueError('Markdown track register out of sync')
    # Resolve local Markdown links in the central index and track register.
    for f in [ROOT/'conductor/index.md', ROOT/'conductor/tracks.md', *(ROOT/t['path']/'index.md' for t in tracks)]:
        for link in re.findall(r'\]\(([^)]+)\)', f.read_text()):
            if not link.startswith(('http://','https://','#')) and not (f.parent/link.split('#')[0]).exists():
                raise ValueError('broken local Conductor link')


def check_sources():
    validate_candidate_sources(json.loads((ROOT/'research/sources.json').read_text())['sources'])


def main():
    checks = []
    def run(name, function):
        started = time.monotonic()
        try:
            function()
        except Exception:
            # Avoid leaking exception payloads or source values into CI.
            result = 'fail'
        else:
            result = 'pass'
        checks.append({'name':name,'result':result,'duration_seconds':round(time.monotonic()-started,3)})
        print(f'{name}: {result}')
    run('source-index-inventory', check_index)
    run('conductor-track-reconciliation', check_tracks)
    run('unadmitted-source-register', check_sources)
    run('unit-tests', lambda: subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,check=True))
    for name in ('local-privacy-secret-guard','document-image-and-history-privacy','native-conductor-activation','full-format-lint-coverage','clinical-model-qualification','hosted-acceptance'):
        checks.append({'name':name,'result':'skip','reason':'Outside bootstrap scope; separately required by Conductor tracks.'})
    failed = any(c['result']=='fail' for c in checks)
    try:
        revision = git('rev-parse','HEAD').decode().strip()
    except subprocess.CalledProcessError:
        revision = 'uncommitted'
    receipt = {'schema_version':1,'repository':'edithatogo/oncoreg-nlp','revision':revision,'generated_at':dt.datetime.now(dt.timezone.utc).isoformat(),'seed':0,'result':'fail' if failed else 'partial','checks':checks}
    out = ROOT/'receipts'/'bootstrap.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(receipt,indent=2)+'\n')
    print(f'Bootstrap scoped checks: {"FAIL" if failed else "PASS"}; overall qualification: {receipt["result"]}.')
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
