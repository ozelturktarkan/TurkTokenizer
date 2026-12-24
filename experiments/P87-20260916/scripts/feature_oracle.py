from common import *
import random
rng=random.Random(8701);pool=['I','İ','ı','i','Evlerimizden','ev','ΣΟΣ','ΟΣ','A\u030a','İ\u0307','e\u0301','ß','中','😀','',"Ankara'nın",'ankara’nın','.',';','!','?','a|b','N-3=','\\','"','\x00','\n','가']
mids=['CASE_ABL','POSS_1_PLUR','AGR_3_SING','PART_DI','CONV_IP','ABILITY','NUMBER_PL','ZERO_NOUN','VOICE_PASS','POLARITY_NEG','M|x',''];pos=['NOUN','VERB','ADJ','ADV','PROPN','-','']
cases=[]
for i in range(5000):
 words=[rng.choice(pool) for _ in range(rng.randrange(1,36))];at=rng.randrange(len(words));events=[[rng.choice(mids),rng.choice(pos)] for _ in range(rng.randrange(13))];key=json.dumps([rng.choice(pool),rng.choice(pos),events,rng.choice(pos)],ensure_ascii=i%2==0,separators=(',',':'));cases.append(dict(words=words,index=at,key=key))
for row in read(P82/'fixtures/smoke.json'):
 words=[s['raw'] for s in row['result']['spans']]
 for i,span in enumerate(row['result']['spans']):
  path=(span.get('proposal') or {}).get('path')
  if path:cases.append(dict(words=words,index=i,key=path['key']))
for key in ['', '[]','["x","NOUN",[],"NOUN"]x','["x","NOUN",[["X"]],"NOUN"]','["\\ud800","NOUN",[],"NOUN"]']:
 cases.append(dict(words=['ev'],index=0,key=key))
cases.append(dict(words=[],index=0,key='[]'));cases.append(dict(words=['ev'],index=1,key='[]'))
path=BASE/'results/feature-cases.jsonl';path.write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in cases),encoding='utf8')
r=subprocess.run([str(BASE/'bin/feature-oracle.exe')],input=path.read_bytes(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
result=json.loads(r.stdout);result.update(cases_sha256=sha(path),old_source_sha256=sha(P86/'src/optimized/features.rs'),new_source_sha256=sha(BASE/'src/engine/features.rs'));write(BASE/'results/feature-oracle.json',result);print(result,flush=True)