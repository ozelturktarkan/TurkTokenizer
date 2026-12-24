from common import *
p=BASE/'src/engine/runtime.rs';s=p.read_text(encoding='utf8')
def replace(before,after):
 global s
 assert s.count(before)==1,(before,s.count(before));s=s.replace(before,after)
replace('path::Path, time::Instant','path::Path, time::Instant, sync::Arc')
replace('struct Cached { raw:Box<str>, serialized:Box<str>, charge:usize }','struct Cached { raw:Box<str>, serialized:Box<str>, charge:usize, prepared:Option<Arc<Vec<Candidate>>>, prepared_charge:usize }')
replace('pub cache_hits:u64,pub cache_misses:u64,','pub cache_hits:u64,pub cache_misses:u64,prepared_hits:u64,prepared_misses:u64,')
replace('cache_hits:0,cache_misses:0,phase_ns:','cache_hits:0,cache_misses:0,prepared_hits:0,prepared_misses:0,phase_ns:')
replace('"serialized_bytes":n(self.cache.iter().map(|e|e.serialized.len()).sum()),','"serialized_bytes":n(self.cache.iter().map(|e|e.serialized.len()).sum()),"prepared_payload_bytes":n(self.cache.iter().map(|e|e.prepared_charge).sum()),"prepared_entries":n(self.cache.iter().filter(|e|e.prepared.is_some()).count()),"prepared_hits":n(self.prepared_hits as usize),"prepared_misses":n(self.prepared_misses as usize),')
replace('Cached{raw:key,serialized,charge}','Cached{raw:key,serialized,charge,prepared:None,prepared_charge:0}')
a=s.index('let mut candidates=Vec::with_capacity(paths.len());');b=s.index('                let ranked=',a);construction=s[a:b]
s=s[:a]+'let candidates=self.prepared_candidates(&raw,paths)?;\n'+s[b:]
method='''    // Public candidates() still only returns the same serialized candidate data.
    // This lazy step runs exactly where process() already checked the codec.
    fn prepared_candidates(&mut self,raw:&str,paths:&[V])->io::Result<Arc<Vec<Candidate>>>{
        // candidates(raw) has just moved or inserted this raw key at the LRU back.
        if let Some(entry)=self.cache.back().filter(|e|e.raw.as_ref()==raw){
            if let Some(prepared)=&entry.prepared{
                self.prepared_hits+=1;return Ok(Arc::clone(prepared));
            }
        }
        self.prepared_misses+=1;
        '''+construction+'''
        // Count vector capacity, owned String capacities, and the Arc allocation.
        // Inline Candidate fields are already covered by size_of::<Candidate>().
        let extra=std::mem::size_of::<Vec<Candidate>>()+2*std::mem::size_of::<usize>()
            +candidates.capacity()*std::mem::size_of::<Candidate>()
            +candidates.iter().map(|c|c.key.capacity()+c.preference.capacity()+c.first_surface.capacity()+c.lexeme_id.capacity()).sum::<usize>();
        let prepared=Arc::new(candidates);
        if self.cache.back().is_some_and(|e|e.raw.as_ref()==raw&&e.charge+extra<=self.cache_limit){
            let mut entry=self.cache.pop_back().unwrap();self.cache_bytes-=entry.charge;
            entry.charge+=extra;entry.prepared_charge=extra;entry.prepared=Some(Arc::clone(&prepared));
            while self.cache_bytes+entry.charge>self.cache_limit{
                let old=self.cache.pop_front().unwrap();self.cache_bytes-=old.charge;
            }
            self.cache_bytes+=entry.charge;self.cache.push_back(entry);
        }
        // If this prepared entry is oversized, keep only its ordinary JSON cache.
        // Ranking and all context-dependent decisions still run on every request.
        Ok(prepared)
    }
'''
replace('    pub fn decode(&mut self,ids:&[u32])',method+'    pub fn decode(&mut self,ids:&[u32])')
p.write_text(s,encoding='utf8')
differences=[p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P89/'src/engine'/p.name)]
assert differences==['runtime.rs'],differences
write(BASE/'results/source-scope.json',dict(status='PASS',changed= differences,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name!='runtime.rs'},a1_ranker_gate_features_numeric_sources_unchanged=True,weights_sha256=sha(DATA/'weights-f32.bin')))
print('Only runtime.rs changed; A1/ranking/gate/features/numeric sources exact')
