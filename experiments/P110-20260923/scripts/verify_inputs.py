from common import *
assert PREV.name=='P108-20260923'
r=read(PREV/'release-receipt.json');assert r['status']=='COMPLETE' and r['engineering']=='PASS'
for rel,h in r['files_sha256'].items():assert sha(PREV/rel)==h,rel
for path,h in r['external_files_sha256'].items():assert sha(Path(path))==h,path
event=read(BASE.parent/'completion-controller-v1/events/P108-20260923.json')
assert event['receipt']['sha256']==sha(PREV/'release-receipt.json')
for i in range(3):
 p=read(PREV/'results'/f'panel-fast-{i}.json')
 for x in p['runs']:
  assert x['wire_sha256']==read(BASE/'effective-protocol.json')['expected_wire_sha256']
write(BASE/'results/input-validation.json',dict(status='PASS',unchanged_binary=str(PREV/'bin/fast.exe'),binary_sha256=sha(PREV/'bin/fast.exe'),verified_receipt_files=len(r['files_sha256']),verified_external=len(r['external_files_sha256']),build_needed=False))
files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted((BASE/'scripts').glob('*.py'))}
files['effective-protocol.json']=sha(BASE/'effective-protocol.json')
external={str(PREV/'release-receipt.json'):sha(PREV/'release-receipt.json'),str(PREV/'bin/fast.exe'):sha(PREV/'bin/fast.exe'),str(P82/'fixtures/corpus.json'):sha(P82/'fixtures/corpus.json'),str(ROOT/'releases/p21-stable/lock.json'):sha(ROOT/'releases/p21-stable/lock.json')}
for p in DATA.rglob('*'):
 if p.is_file():external[str(p)]=sha(p)
for p in [P83/'data/kinds.bin',P84/'data/bpe.bin',ROOT/'MUHALIF-CALISMA-USULU.md']:external[str(p)]=sha(p)
write(BASE/'pre-validation-freeze.json',dict(files_sha256=files,external_files_sha256=external))
print('INPUTS VERIFIED AND FROZEN',flush=True)

failed=BASE.parent/'P109-20260923'
failed_event=read(BASE/'recovery-source/failed-event.json');assert failed_event['status']=='failed'
assert not (failed/'summary.json').exists() and not (failed/'results/run-0.json').exists()
pre=read(BASE/'pre-validation-freeze.json')
for p in failed.rglob('*'):
 if p.is_file():pre['external_files_sha256'][str(p)]=sha(p)
(BASE/'pre-validation-freeze.json').write_text(json.dumps(pre,ensure_ascii=False,indent=2),encoding='utf8')
