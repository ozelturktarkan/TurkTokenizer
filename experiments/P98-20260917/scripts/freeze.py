from common import *
import datetime
assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P97/'src/engine'/p.name))==['features.rs','ranking.rs']
files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for folder in ['src','scripts','bin'] for p in sorted((BASE/folder).rglob('*')) if p.is_file()}
files['effective-protocol.json']=sha(BASE/'effective-protocol.json')
files['results/previous-assessment.json']=sha(BASE/'results/previous-assessment.json')
files['results/source-scope.json']=sha(BASE/'results/source-scope.json')
paths=[P87/'results/feature-cases.jsonl',P94/'release-receipt.json',P97/'release-receipt.json',P97/'bin/fast.exe',P82/'fixtures/corpus.json',P82/'fixtures/edges.json',P84/'data/prepared.json.gz',DATA/'weights-f32.bin',ROOT/'releases/p21-stable/lock.json',ROOT/'releases/selected.json',ROOT/'P91-SCOPE-APPROVAL.md']
write(BASE/'pre-validation-freeze.json',dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256=files,external_files_sha256={str(p):sha(p) for p in paths}))
print('FROZEN',len(files),flush=True)
