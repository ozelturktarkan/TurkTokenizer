from common import *
p=BASE/'src/engine/runtime.rs';s=p.read_text(encoding='utf8')
def one(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
assert s.count('Arc<Vec<Candidate>>')==2;s=s.replace('Arc<Vec<Candidate>>','Arc<Prepared>')
one('struct Cached {','struct Prepared { candidates:Vec<Candidate>,physical:Vec<Vec<Part>>,search_complete:bool }\nstruct Cached {')
one('fn prepared_candidates(&mut self,raw:&str,paths:&[V])->io::Result<Arc<Prepared>>{','fn prepared_candidates(&mut self,raw:&str,paths:&[V],search_complete:bool)->io::Result<Arc<Prepared>>{')
one('let mut candidates=Vec::with_capacity(paths.len());','let mut candidates=Vec::with_capacity(paths.len());let mut physical=Vec::with_capacity(paths.len());')
one('forced:None});','forced:None});physical.push(pp);')
one('let extra=std::mem::size_of::<Vec<Candidate>>()','let extra=std::mem::size_of::<Prepared>()')
one('+candidates.iter().map(|c|c.key.capacity()+c.preference.capacity()+c.first_surface.capacity()+c.lexeme_id.capacity()).sum::<usize>();','+candidates.iter().map(|c|c.key.capacity()+c.preference.capacity()+c.first_surface.capacity()+c.lexeme_id.capacity()).sum::<usize>()\n            +physical.capacity()*std::mem::size_of::<Vec<Part>>()\n            +physical.iter().map(|pp|pp.capacity()*std::mem::size_of::<Part>()+pp.iter().map(|p|p.kind.capacity()+p.key.capacity()+p.surface.capacity()).sum::<usize>()).sum::<usize>();')
one('let prepared=Arc::new(candidates);','let prepared=Arc::new(Prepared{candidates,physical,search_complete});')
helper='''    // Encode-only cache hits need no JSON metadata. Full/audit callers still
    // parse the original serialized value and obtain the same complete result.
    fn cached_prepared(&mut self,raw:&str)->Option<Arc<Prepared>>{
        let i=self.cache.iter().position(|e|e.raw.as_ref()==raw)?;
        let prepared=Arc::clone(self.cache[i].prepared.as_ref()?);
        let entry=self.cache.remove(i).unwrap();self.cache.push_back(entry);
        self.cache_hits+=1;self.prepared_hits+=1;Some(prepared)
    }
'''
one('    // Public candidates() still',helper+'    // Public candidates() still')
one('let mut decision=V::Null;let mut ad=V::Null;let mut chosen=V::Null;let mut edge=V::Null;','let mut decision=V::Null;let mut ad=V::Null;let mut chosen=V::Null;let mut edge=V::Null;\n            let mut selected_parts:Option<(Arc<Prepared>,usize)>=None;')
one('let time=Instant::now();let native=self.candidates(&raw)?;self.phase_ns[1]+=time.elapsed().as_nanos();','let time=Instant::now();let hot=if !full&&!audit{self.cached_prepared(&raw)}else{None};\n                let native=if hot.is_some(){V::Null}else{self.candidates(&raw)?};self.phase_ns[1]+=time.elapsed().as_nanos();')
one('let time=Instant::now();let paths=native.get("paths").array();let candidates=self.prepared_candidates(&raw,paths)?;','let time=Instant::now();let paths=if native==V::Null{&[][..]}else{native.get("paths").array()};\n                let prepared=match hot{Some(p)=>p,None=>self.prepared_candidates(&raw,paths,native.get("search_complete").boolean())?};\n                let candidates=&prepared.candidates;')
one('if let Some(selected)=ranked.selected {','if let Some(selected)=ranked.selected {\n                    selected_parts=Some((Arc::clone(&prepared),selected));')
one('chosen=if full||audit {paths[selected].clone()}else{obj!("parts":paths[selected].get("parts").clone())};','chosen=if full||audit {paths[selected].clone()}else{V::Null};')
one('gate_decision.as_ref(),native.get("search_complete").boolean(),','gate_decision.as_ref(),prepared.search_complete,')
one('let encoded=if accepted{self.codec.encode_path(&parts(&chosen),raw.as_bytes())?.map_err(|_|json::err("P11_MORPH_ROUNDTRIP"))?}else{codec::encode(raw.as_bytes())};','let encoded=if accepted{\n                let (prepared,index)=selected_parts.as_ref().ok_or_else(||json::err("missing selected physical path"))?;\n                self.codec.encode_path(&prepared.physical[*index],raw.as_bytes())?.map_err(|_|json::err("P11_MORPH_ROUNDTRIP"))?\n            }else{codec::encode(raw.as_bytes())};')
p.write_text(s,encoding='utf8')
differences=[p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P91/'src/engine'/p.name)];assert differences==['runtime.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=differences,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name!='runtime.rs'},a1_ranker_gate_features_numeric_sources_unchanged=True,weights_sha256=sha(DATA/'weights-f32.bin')))
print('P92 runtime-only hot JSON avoidance prepared')
