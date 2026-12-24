from common import *
import datetime
assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if not (PREV/'src/engine'/p.name).exists() or sha(p)!=sha(PREV/'src/engine'/p.name))==['lib.rs','projection.rs','rule_context.rs','rule_transition.rs','rule_values.rs','search_state.rs']
files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for folder in ['src','scripts','bin'] for p in sorted((BASE/folder).rglob('*')) if p.is_file()}
for rel in ['effective-protocol.json','results/previous-assessment.json','results/source-scope.json']:files[rel]=sha(BASE/rel)
paths=[P105/'release-receipt.json',P103/'release-receipt.json',PREV/'release-receipt.json',PREV/'bin/fast.exe',P101/'release-receipt.json',P94/'release-receipt.json',P82/'fixtures/corpus.json',P82/'fixtures/edges.json',P84/'data/prepared.json.gz',DATA/'weights-f32.bin',ROOT/'releases/p21-stable/lock.json',ROOT/'releases/selected.json',ROOT/'P91-SCOPE-APPROVAL.md']
write(BASE/'pre-validation-freeze.json',dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256=files,external_files_sha256={str(p):sha(p) for p in paths}))
print('FROZEN',len(files),flush=True)
