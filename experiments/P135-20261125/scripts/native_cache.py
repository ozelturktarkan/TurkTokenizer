"""Only frozen native morphology; local preparation cache. Never loads an SLM."""
from common import *
import sqlite3,subprocess,collections
from matcher import WORDS,norm

def requests(public):
 clauses=sorted({s for p in public for s in p['sentences']})
 words=sorted({m.group() for p in public for m in WORDS.finditer(p['question']) if norm(m.group()) not in ('kim','kimin')}|{s for p in public for s in p['choices'] if s!='Belirtilmedi'})
 return [('binding',s) for s in clauses]+[('candidates',s) for s in words]

def inventory(public):
 paths=[EXP/'P132-20261125/data/native-cache.sqlite',EXP/'P131-20261125/data/native-cache.sqlite',EXP/'P129-20260924/data/native-cache.sqlite']
 prior=read(PREV/'data/native-evidence.json');cached={(r['kind'],r['text']):r['payload'] for r in prior['records']}
 dbs=[sqlite3.connect(p.as_uri()+'?mode=ro&immutable=1',uri=True) for p in paths];found={};missing=[];provenance={}
 try:
  for kind,text in requests(public):
   if (kind,text) in cached:
    found[kind,text]=cached[kind,text];provenance[kind,text]=str(PREV/'data/native-evidence.json');continue
   raw=dbs[0].execute('SELECT payload FROM cache WHERE kind=? AND text=?',(kind,text)).fetchone();source=paths[0]
   if raw:payload=json.loads(raw[0])
   elif kind=='binding':
    raw=dbs[1].execute('SELECT binding FROM cache WHERE text=?',(text,)).fetchone();source=paths[1]
    if raw:payload=json.loads(raw[0])
    else:
     raw=dbs[2].execute('SELECT payload FROM cache WHERE text=?',(text,)).fetchone();source=paths[2]
     if raw:payload=json.loads(raw[0])['binding']
   if raw:found[kind,text]=payload;provenance[kind,text]=str(source)
   else:missing.append((kind,text))
 finally:
  for db in dbs:db.close()
 return found,missing,provenance

class RPC:
 def __init__(self,kind):
  self.kind=kind
  if kind=='binding':args=[EXP/'P128-20260924/bin/binding.exe',EXP/'P81-20260916/data',EXP/'P128-20260924/data/frames.json',EXP/'P84-20260916/data/bpe.bin']
  else:args=[EXP/'P119-20260923/bin/candidate.exe',EXP/'P81-20260916/data',EXP/'P83-20260916/data/kinds.bin',EXP/'P84-20260916/data/bpe.bin','4194304']
  self.err=(BASE/f'logs/native-{kind}.log').open('ab')
  self.p=subprocess.Popen(list(map(str,args)),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.err,creationflags=subprocess.CREATE_NO_WINDOW)
 def call(self,text):
  self.p.stdin.write((json.dumps(dict(op='analyze' if self.kind=='binding' else 'candidates',text=text),ensure_ascii=False)+'\n').encode());self.p.stdin.flush()
  raw=self.p.stdout.readline();assert raw,'Frozen native exited';r=json.loads(raw);assert r['ok'],r
  return r['result']['binding'] if self.kind=='binding' else r['result']
 def close(self):
  self.p.stdin.close()
  try:self.p.wait(timeout=30)
  except subprocess.TimeoutExpired:self.p.terminate();self.p.wait(timeout=10);raise
  finally:self.err.close()
  assert self.p.returncode==0

def build_cache(public):
 assert not (BASE/'data/native-evidence.json').exists()
 found,missing,provenance=inventory(public)
 save(BASE/'controls/native-inventory.json',dict(at=now(),requested=len(requests(public)),cached=len(found),missing=missing,model_calls=0))
 log(f'NATIVE PREP: cached={len(found)}, missing={len(missing)}; frozen morphology only, SLM=0')
 procs={}
 try:
  for key in missing:
   kind,text=key
   if kind not in procs:procs[kind]=RPC(kind)
   found[key]=procs[kind].call(text);provenance[key]='fresh_frozen_native'
 finally:
  for proc in procs.values():proc.close()
 output=[]
 for kind,text in requests(public):output.append(dict(kind=kind,text=text,payload=found[kind,text],source=provenance[kind,text]))
 save(BASE/'data/native-evidence.json',dict(records=output,counts=dict(requested=len(output),cache_hits=len(output)-len(missing),native_calls=len(missing)),native_identity=digest({p:h for p,h in read(BASE/'external-sources.json')['files_sha256'].items() if any(t in p for t in ['P119-','P128-','P81-','P111-'])})))

def load_cache():return {(r['kind'],r['text']):r['payload'] for r in read(BASE/'data/native-evidence.json')['records']}
def candidate(cache,word):
 p=cache['candidates',word];assert p['raw']==word
 return dict(raw=word,search_complete=p['search_complete'],candidates=[dict(key=x['key']) for x in p['paths']])