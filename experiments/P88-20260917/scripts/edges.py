from common import *
fixture=read(P82/'fixtures/edges.json');baseline=Native(str(P87/'bin/fast.exe'),0)
candidates={r['text']:baseline.call('candidates',text=r['text']) for r in fixture['candidates']};analyses={r['text']:baseline.call('audit',text=r['text']) for r in fixture['texts']};baseline.close();results=[]
for arm in ['state','rows','fast']:
 n=Native(arm+'.exe',0)
 for raw,expected in candidates.items():assert n.call('candidates',text=raw)==expected,(arm,'candidate',raw)
 for r in fixture['texts']:
  out=n.call('audit',text=r['text']);assert out==analyses[r['text']],(arm,'audit',r['text']);assert out['analysis']==r['result'],(arm,'gold',r['text'])
 n.close();results.append(dict(arm=arm,full_candidate_cases=len(candidates),full_gold_analyses=len(analyses),cache_limit=0))
write(BASE/'results/edge-validation.json',dict(status='PASS',arms=results,source_sha256=sha(P82/'fixtures/edges.json')));print('P88 edge comparisons PASS',flush=True)