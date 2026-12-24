from common import *
import datetime
files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for folder in ['src','scripts','bin'] for p in sorted((BASE/folder).rglob('*')) if p.is_file()}
files['protocol.json']=sha(BASE/'protocol.json')
paths=[P93/'release-receipt.json',P93/'bin/fast.exe',P82/'fixtures/corpus.json',P82/'fixtures/smoke.json',P80/'data/task-eval.json',P84/'data/prepared.json.gz',DATA/'weights-f32.bin',ROOT/'releases/p21-stable/lock.json',ROOT/'releases/selected.json']
write(BASE/'pre-validation-freeze.json',dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256=files,external_files_sha256={str(p):sha(p) for p in paths}))
print('FROZEN',len(files),flush=True)
