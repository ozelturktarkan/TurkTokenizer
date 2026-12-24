from pathlib import Path
B=Path(__file__).resolve().parents[1]
assert not (B/"src-v2").exists()
(B/"src-v2").mkdir()
for p in (B/"src").glob("*.rs"):(B/"src-v2"/p.name).write_bytes(p.read_bytes())
s=(B/"scripts/p76_support.py").read_text(encoding="utf8")
s=s.replace("protocol-v1.json","protocol-v2.json").replace("a1_lexicon_v1.exe","a1_lexicon_v2.exe").replace("P76A23v1","P76A23v2")
s=s.replace(' def close(self):\n  self.send',' def close(self):\n  cache=self.lex_cache()\n  self.send')
s=s.replace('return dict(loaded=self.loaded,final=final,calls=self.calls,','return dict(loaded=self.loaded,final=final,calls=self.calls,cache_stats=cache,')
s+='''\n def lex_cache(self):
  self.send(uint(23));values=struct.unpack("<QQQQQQQ",self.take(56))
  result=dict(zip(("hits","misses","entries","retained_bytes","peak_retained_bytes","evictions","oversize_skips"),values))
  assert result["entries"]<=128 and result["retained_bytes"]<=65536 and result["peak_retained_bytes"]<=65536
  return result
'''
(B/"scripts/p76_support_v2.py").write_text(s,encoding="utf8")
s=(B/"scripts/bridge.py").read_text(encoding="utf8").replace("from p76_support import *","from p76_support_v2 import *")
(B/"scripts/bridge_v2.py").write_text(s,encoding="utf8")
s=(B/"scripts/experiment.py").read_text(encoding="utf8").replace("from p76_support import *","from p76_support_v2 import *").replace("from bridge import install","from bridge_v2 import install")
s=s.replace("v1","v2").replace('BASE/"src"','BASE/"src-v2"').replace('BASE/"src/main.rs"','BASE/"src-v2/main.rs"')
s=s.replace('stage="P76",files_sha256','stage="P76-v2",cache_limit_bytes=65536,cache_max_entries=128,v1_stop_record_sha256=sha(BASE/"results/regression-stop-v1.json"),files_sha256')
s=s.replace('def basics():','def basics():')
needle='write(BASE/"results/basics-v2.json",dict(status="PASS",counts=counts,seed_entries=seed_entries,allowed_entries=allowed_entries,'
cache_test='''# Explicit positive and negative hits, evictions, and oversized-key bypass.
 cache_before=c.lex_cache()
 for _ in range(3):
  for kind,key in [(1,"ev"),(1,"P76-absent"),(4,next(iter(p.name_readings)))]:
   identical(c.lex_lookup(kind,[key])[0],maps[["lex_entries","lex_by_stem","lex_seed_index","replay_lexemes","name_readings","bound_seeds"][kind]].get(key),"cache hit")
 for batch in batches(["P76-evict-"+str(i) for i in range(300)]):
  assert c.lex_lookup(1,batch)==[None]*len(batch)
 oversized="P76-long-"+("x"*70000)
 assert c.lex_lookup(1,[oversized,oversized])==[None,None]
 for key in ["ev","P76-absent"]:identical(c.lex_lookup(1,[key])[0],p.lexicon.by_stem.get(key),"post eviction")
 cache_after=c.lex_cache()
 assert cache_after["hits"]>cache_before["hits"] and cache_after["evictions"]>cache_before["evictions"]
 assert cache_after["oversize_skips"]>=cache_before["oversize_skips"]+2
 counts["cache_extra_lookups"]=313
 '''
assert needle in s;s=s.replace(needle,cache_test+needle)
s=s.replace('seed_trace_sha256=case_hash.hexdigest(),','seed_trace_sha256=case_hash.hexdigest(),cache_before=cache_before,cache_after=cache_after,')
(B/"scripts/experiment_v2.py").write_text(s,encoding="utf8")
s=(B/"scripts/warm_stress.py").read_text(encoding="utf8").replace("from p76_support import *","from p76_support_v2 import *").replace("from bridge import install","from bridge_v2 import install").replace("v1","v2").replace('BASE/"scripts/bridge.py"','BASE/"scripts/bridge_v2.py"').replace('BASE/"scripts/experiment.py"','BASE/"scripts/experiment_v2.py"')
(B/"scripts/warm_stress_v2.py").write_text(s,encoding="utf8")
s=(B/"src-v2/main.rs").read_text(encoding="utf8").replace("P76A23v1","P76A23v2").replace("20..=22","20..=23")
(B/"src-v2/main.rs").write_text(s,encoding="utf8")
s=(B/"src-v2/lexicon.rs").read_text(encoding="utf8")
s=s.replace('pub struct Store {lexemes:File,count:u64,length:u64,maps:Vec<Table>}','''struct CacheEntry {kind:usize,key:String,value:Option<Vec<u8>>}
pub struct Store {lexemes:File,count:u64,length:u64,maps:Vec<Table>,cache:Vec<CacheEntry>,retained:usize,peak_retained:usize,hits:u64,misses:u64,evictions:u64,oversize_skips:u64}
''')
s=s.replace('Ok(Self{lexemes,count,length,maps})','''let cache=Vec::with_capacity(128);let retained=cache.capacity()*std::mem::size_of::<CacheEntry>();
  Ok(Self{lexemes,count,length,maps,cache,retained,peak_retained:retained,hits:0,misses:0,evictions:0,oversize_skips:0})''')
# Existing read paths now go through the bounded exact-value cache. Cached None is a real miss.
s=s.replace('self.maps[4].get(id)?','self.map(4,id)?').replace('self.maps[2].get(&word[..end])?','self.map(2,&word[..end])?').replace('self.maps[5].get(&word[..end])?','self.map(5,&word[..end])?').replace('self.maps[kind].get(key)?','self.map(kind,key)?')
needle=' pub fn at(&mut self,id:u32)->io::Result<Lexeme>{'
insert=''' fn map(&mut self,kind:usize,key:&str)->io::Result<Option<Vec<u8>>>{
  if let Some(e)=self.cache.iter().find(|e|e.kind==kind && e.key==key){self.hits+=1;return Ok(e.value.clone());}
  self.misses+=1;let value=self.maps[kind].get(key)?;
  let fixed=self.cache.capacity()*std::mem::size_of::<CacheEntry>();let needed=key.len()+value.as_ref().map_or(0,Vec::len);
  if fixed+needed>65536{self.oversize_skips+=1;return Ok(value);}
  let entry=CacheEntry{kind,key:key.to_owned(),value:value.clone()};
  let charge=entry.key.capacity()+entry.value.as_ref().map_or(0,Vec::capacity);
  if fixed+charge>65536{self.oversize_skips+=1;return Ok(value);}
  while self.cache.len()>=128 || self.retained+charge>65536{
   let old=self.cache.remove(0);self.retained-=old.key.capacity()+old.value.as_ref().map_or(0,Vec::capacity);self.evictions+=1;
  }
  self.retained+=charge;self.cache.push(entry);self.peak_retained=self.peak_retained.max(self.retained);
  debug_assert!(self.retained<=65536 && self.cache.len()<=128);Ok(value)
 }
 pub fn stats<W:Write>(&self,w:&mut W)->io::Result<()>{
  for n in [self.hits,self.misses,self.cache.len()as u64,self.retained as u64,self.peak_retained as u64,self.evictions,self.oversize_skips]{w.write_all(&n.to_le_bytes())?;}Ok(())
 }
'''
assert needle in s;s=s.replace(needle,insert+needle)
s=s.replace('  _=>return Err(io::Error::other("lexicon command"))','  23=>store.stats(w)?,\n  _=>return Err(io::Error::other("lexicon command"))')
(B/"src-v2/lexicon.rs").write_text(s,encoding="utf8")
import ast
for q in (B/"scripts").glob("*.py"):ast.parse(q.read_text(encoding="utf8"))
print("V2 SYNTAX PASS")