from common import *
import datetime
files={p.relative_to(BASE).as_posix():sha(p) for folder in ['scripts','bin'] for p in sorted((BASE/folder).rglob('*')) if p.is_file()}
for f in ['effective-protocol.json','DESIGN-REVIEW.md']:files[f]=sha(BASE/f)
external=dict(read(PREV/'pre-validation-freeze.json')['external_files_sha256'])
for p in [PREV/'release-receipt.json',PREV/'bin/baseline.exe',PREV/'bin/profile.exe',ROOT/'DEGERLENDIRME-P113.md',*sorted((PREV/'src').rglob('*.rs'))]:external[str(p)]=sha(p)
write(BASE/'pre-validation-freeze.json',dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256=files,external_files_sha256=external))
print('FROZEN',len(files),len(external),flush=True)
