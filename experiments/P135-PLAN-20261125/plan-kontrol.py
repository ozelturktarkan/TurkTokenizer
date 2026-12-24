"""Only P135 plan arithmetic, reference integrity and document checks; no execution package."""
import ast, collections, datetime, hashlib, html, itertools, json, re
from pathlib import Path
from html.parser import HTMLParser
B=Path(__file__).resolve().parent
ROOT=Path(r'C:/TurkTokenizer')
OLD=B.parent/'P134-20261125'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,x):(B/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=read(B/'protocol.json'); sel=read(B/'referans-secimi.json')
base=tuple(p['options']['base']);perms=[tuple(x) for x in p['options']['all_permutations_lexicographic_base_index']];rot=[tuple(x) for x in p['options']['B_C_rotations']]
assert len(perms)==len(set(perms))==24
for label in base: assert collections.Counter(x.index(label) for x in perms)=={i:6 for i in range(4)}
xy=collections.Counter((x.index('ressam'),x.index('Belirtilmedi')) for x in perms)
assert len(xy)==12 and set(xy.values())=={2} and all(a!=b for a,b in xy)
for a,b in xy:
    rest=[tuple(v for i,v in enumerate(x) if i not in (a,b)) for x in perms if x.index('ressam')==a and x.index('Belirtilmedi')==b]
    assert set(rest)=={('yazar','memur'),('memur','yazar')}
views=tuple(p['display_factorial']['arms']); orders=('VSO','SVO');caps=(0,1)
def natural(order):return (0,1) if order=='VSO' else (1,0)
# Abstract factor keys only; no rendered prompts or executable input records are emitted.
A=set();BB=set();C=set()
for obj,order,opts in itertools.product(('resim','tahta'),orders,perms):
    ac,vc=natural(order);A.add(('ressam',obj,False,'subject',order,ac,vc,opts,'SF'))
for obj,order,ac,vc,opts,v in itertools.product(('resim','tahta'),orders,caps,caps,rot,views):
    BB.add(('ressam',obj,False,'subject',order,ac,vc,opts,v))
oldrows=[json.loads(s) for s in (OLD/'results/all-416-questions.jsonl').read_text(encoding='utf-8').splitlines()]
diag={r['id']:r for r in oldrows if r['cohort']=='diagnostic'}
assert len(diag)==128 and set(diag)==set(sel['old_diagnostic_ids'])
assert len(sel['guard_ids'])==112 and len(sel['focus_ids'])==16
assert set(sel['guard_ids']).isdisjoint(sel['focus_ids'])
assert set(sel['guard_ids'])|set(sel['focus_ids'])==set(diag)
for row_id in sel['guard_ids']:
    r=diag[row_id]; ac,vc=natural(r['order'])
    for v in views:C.add((r['actor'],r['object'],r['owner_present'],r['role'],r['order'],ac,vc,tuple(r['choices']),v))
assert [len(A),len(BB),len(C),len(A&BB),len(A&C),len(BB&C)]==[96,256,448,16,0,0]
allkeys=A|BB|C
assert len(allkeys)==784
viewcounts=dict(collections.Counter(k[-1] for k in allkeys)); assert viewcounts==p['budget']['main_by_view']
publickeys={k[:-1] for k in allkeys}; assert len(publickeys)==256
fourview=sum(all((*k,v) in allkeys for v in views) for k in publickeys);assert fourview==176
contexts={k[:3]+k[4:7] for k in allkeys};assert len(contexts)==28
context_roles={k[:7] for k in allkeys};assert len(context_roles)==44
cat=lambda k: ('subject_owner_present' if k[2] else 'subject_owner_absent') if k[3]=='subject' else ('owner_present' if k[2] else 'owner_absent')
categories=dict(collections.Counter(cat(k) for k in allkeys));assert categories==p['budget']['main_categories']
gold=lambda k:k[0] if k[3]=='subject' else ('memur' if k[2] else 'Belirtilmedi')
letters=collections.Counter(k[7].index(gold(k)) for k in allkeys);assert letters=={i:196 for i in range(4)}
old_archive_keys=set()
for r in diag.values():
    ac,vc=natural(r['order']);k=(r['actor'],r['object'],r['owner_present'],r['role'],r['order'],ac,vc,tuple(r['choices']),'SF')
    assert k in allkeys;old_archive_keys.add(k)
assert len(old_archive_keys)==128
assert len(sel['old_SF_error_ids'])==8 and sel['K_extra_id'] in sel['focus_ids']
assert len(sel['old_288_archive_only_ids'])==288
assert len(sel['sentinel_ids'])==len(set(sel['sentinel_ids']))==16
axis_pairs={}
for axis in (4,5,6):
    for k in BB:
        changed=list(k);changed[axis]=('SVO' if k[4]=='VSO' else 'VSO') if axis==4 else 1-k[axis]
        assert tuple(changed) in BB
    axis_pairs[{4:'order',5:'actor_case',6:'verb_case'}[axis]]=len(BB)//2
viewpg={name:(v['P'],v['G']) for name,v in p['display_factorial']['arms'].items()}
pgview={v:k for k,v in viewpg.items()}
for axis in (0,1):
    for k in BB:
        pg=list(viewpg[k[-1]]);pg[axis]=1-pg[axis];other=(*k[:-1],pgview[tuple(pg)]);assert other in BB
    axis_pairs['P' if axis==0 else 'G']=len(BB)//2
assert len([k for k in BB if k[-1]=='P0G0' and k[4]=='VSO'])==32
assert p['budget']['total_model_calls_future_only']==784+2*16==816
assert p['instruction']==read(OLD/'protocol.json')['arms']['SF']['instruction']
assert p['model']['checkpoint_sha256']==read(OLD/'protocol.json')['model']['checkpoint_sha256']
assert all(p['authorized_now'][k] is False for k in ['working_dataset','runner','native_calls','model_inference','training'])
assert all(p['executed_now'][k]==0 for k in ['new_model_calls','new_native_calls','training_steps','new_checkpoints'])
assert not (B/'BASLAT.cmd').exists() and not (B/'data').exists() and not (B/'results').exists()
for s in B.glob('*.py'):ast.parse(s.read_text(encoding='utf-8-sig'))
text=(B/'DENEY-PLANI.txt').read_text(encoding='utf-8-sig')
assert all(s in text for s in ['784','816','Belirtilmedi','ANALYSIS_UNKNOWN','512','24 farklı'])
body=[]
for i,block in enumerate(re.split(r'\n\s*\n',text.strip())):
    lines=block.splitlines()
    if i==0:body.append('<h1>'+html.escape(lines[0])+'</h1><p class="badge">'+html.escape(' · '.join(lines[1:]))+'</p>');continue
    if re.match(r'^\d+\. ',lines[0]):
        body.append('<h2>'+html.escape(lines.pop(0))+'</h2>')
    body.extend('<p>'+html.escape(line)+'</p>' for line in lines)
summary='<table><thead><tr><th>Blok</th><th>Ölçüm</th><th>Planlı çağrı</th></tr></thead><tbody><tr><td>A</td><td>24 şık sırası; SF</td><td>96</td></tr><tr><td>B</td><td>Diziliş × iki büyük harf × iki gösterim</td><td>256</td></tr><tr><td>C</td><td>Rol ve sahiplik koruma</td><td>448</td></tr><tr><td>Ortak</td><td>A/B aynı SF girdisi bir kez</td><td>−16</td></tr><tr><td>Ana</td><td>Benzersiz fiziksel girdiler</td><td>784</td></tr><tr><td>Kontrol</td><td>16 SF sentineli başta/sonda</td><td>32</td></tr><tr><td>Toplam</td><td>Yalnız ileride çalıştırılırsa</td><td>816</td></tr></tbody></table>'
page='<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P135 — SF pilot planı</title><style>body{margin:0;background:#f3f6f8;color:#172e43;font:16px/1.65 system-ui,sans-serif}main{max-width:1100px;margin:24px auto;padding:28px;background:white}h1{line-height:1.25}h2{margin-top:36px;padding-bottom:8px;border-bottom:1px solid #c9d6e0}.badge{background:#e9f1ea;padding:12px}table{width:100%;border-collapse:collapse;margin:20px 0}th,td{border:1px solid #c9d6e0;padding:9px;text-align:left}th{background:#eef3f7}p{overflow-wrap:anywhere}@media print{body,main{background:white;margin:0;padding:0}tr{break-inside:avoid}}</style></head><body><main>'+''.join(body[:2])+summary+''.join(body[2:])+'</main></body></html>'
(B/'DENEY-PLANI.html').write_text(page,encoding='utf-8')
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.h2=0
    def handle_starttag(self,t,a):
        if t=='h2':self.h2+=1
parser=Parser();parser.feed(page);assert parser.h2==12
for f in B.iterdir():
    if f.is_file() and f.suffix in ('.json','.txt','.html','.py'):assert '\ufffd' not in f.read_text(encoding='utf-8-sig'),str(f)
source=read(B/'kaynak-makbuzu.json')
for k in ('files_sha256','P21_files_sha256'):
    for path,h in source[k].items():assert sha(Path(path))==h,path
tech=read(OLD/'results/technical.json');assert tech['calls']==1344 and tech['optimizer_steps']==0
result=dict(status='PASS_PLAN_ONLY',at=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_files=len(source['files_sha256']),P21_files=len(source['P21_files_sha256']),block_counts={'A':len(A),'B':len(BB),'C':len(C),'A_B_overlap':len(A&BB)},unique_main=784,future_total=816,view_counts=viewcounts,main_categories=categories,correct_letter_counts={chr(65+i):n for i,n in sorted(letters.items())},public_option_rows=256,raw_contexts=28,context_role_cases=44,paired_four_view_rows=176,original_SF_replay_rows=128,sentinels=16,full_permutation_layouts=24,valid_actor_absence_position_pairs=12,distractor_orders_per_pair=2,matched_B_binary_axis_pairs=axis_pairs,clean_display_order_pairs=32,html_sections=parser.h2,old_P134_calls_unchanged=1344,all_source_hashes_unchanged=True,new_model_calls=0,new_native_calls=0,training_steps=0,new_checkpoints=0,new_working_dataset=False,new_runner=False,prompt_token_length_checks='DEFERRED_NOT_RUN',native_case_binding_checks='DEFERRED_NOT_RUN',GPU_archive_replay='DEFERRED_NOT_RUN')
save('PLAN-KONTROL.json',result)
save('plan-makbuzu.json',dict(status='PLAN_COMPLETE_NO_EXECUTION',at=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={f.name:sha(f) for f in sorted(B.iterdir()) if f.is_file() and f.name not in ['plan-makbuzu.json','tamamlama-makbuzu.json']},new_model_calls=0,new_native_calls=0,training_steps=0))
print(json.dumps(result,ensure_ascii=False,indent=2))
