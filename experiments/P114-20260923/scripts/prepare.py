from common import *
for old in [PREV,BASE.parent/'P111-20260923']:
 r=read(old/'release-receipt.json');assert r['status']=='COMPLETE' and r['engineering']=='PASS'
 for rel,h in r['files_sha256'].items():assert sha(old/rel)==h,(old,rel)
 for path,h in r['external_files_sha256'].items():assert sha(path)==h,path
assert sha(BASE/'bin/runtime.exe')==sha(PREV/'bin/baseline.exe')
assert sha(BASE/'bin/profile.exe')==sha(PREV/'bin/profile.exe')
idx=Path(os.environ['TURKTOKENIZER_LOOKUP_INDEX']);assert idx==BASE.parent/'P111-20260923/data/lookup-index.bin'
assert sha(idx)=='f142b4051e635f6f9f8f8fbf9b18f7db9a8a2ef99dbe4e8612be46c7da65f241'
write(BASE/'results/preparation.json',dict(status='PASS',code_changed=False,binaries={n:sha(BASE/'bin'/n) for n in ['runtime.exe','profile.exe']},index_path=str(idx),index_sha256=sha(idx),intervention='Same executable, only cache byte budget4MiB/8MiB, same1024entry cap'))
print('IDENTICAL BINARIES AND HISTORY PASS',flush=True)
