from common import *
import datetime
files={p.relative_to(BASE).as_posix():sha(p) for folder in ['src','scripts','bin'] for p in sorted((BASE/folder).rglob('*')) if p.is_file()}
for f in ['effective-protocol.json','DESIGN-REVIEW.md','source-edits.json']:files[f]=sha(BASE/f)
paths=[PREV/'release-receipt.json',PREV/'bin/fast.exe',PREV/'data/lookup-index.bin',P82/'fixtures/corpus.json',P82/'fixtures/edges.json',P82/'fixtures/smoke.json',P84/'data/prepared.json.gz',P83/'data/kinds.bin',P84/'data/bpe.bin',P80/'data/task-eval.json',ROOT/'results_architecture_p56/bpe32k.json',ROOT/'releases/p21-stable/lock.json',ROOT/'releases/selected.json',ROOT/'P91-SCOPE-APPROVAL.md',ROOT/'MUHALIF-CALISMA-USULU.md',P84/'src/bpe.rs',P84/'src/packet.rs',P85/'src/word.rs']
paths.append(BASE.parent/'P112-20260923/failure-receipt.json')
paths+=sorted(p for p in DATA.rglob('*') if p.is_file())
write(BASE/'pre-validation-freeze.json',dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256=files,external_files_sha256={str(p):sha(p) for p in paths}))
print('FROZEN',len(files),flush=True)
