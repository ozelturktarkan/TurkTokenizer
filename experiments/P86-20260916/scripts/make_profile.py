from pathlib import Path
import hashlib
DEST=Path('V:/TurkTokenizer/Deneyler/P86-20260916');SOURCE=DEST.parent/'P82-20260916/src';target=DEST/'src/profile'
target.mkdir(exist_ok=False)
manifest={}
for p in SOURCE.glob('*.rs'):
 data=p.read_bytes();manifest[p.name]=hashlib.sha256(data).hexdigest();(target/p.name).write_bytes(data)
p=target/'runtime.rs';s=p.read_text(encoding='utf8')
s=s.replace('pub phase_ns:[u128;5],','pub phase_ns:[u128;5],pub detail_ns:[u128;4],').replace('phase_ns:[0;5],','phase_ns:[0;5],detail_ns:[0;4],')
s=s.replace('let ranked=ranking::rank(', 'self.detail_ns[0]+=time.elapsed().as_nanos();let detail_time=Instant::now();let ranked=ranking::rank(',1)
s=s.replace('let mut score_map=','self.detail_ns[1]+=detail_time.elapsed().as_nanos();let detail_time=Instant::now();let mut score_map=',1)
s=s.replace('self.phase_ns[2]+=time.elapsed().as_nanos();','self.detail_ns[2]+=detail_time.elapsed().as_nanos();self.phase_ns[2]+=time.elapsed().as_nanos();',1)
s=s.replace('        if self.decode_bytes(&ids)?','        let detail_time=Instant::now();if self.decode_bytes(&ids)?',1)
s=s.replace('        let result=if full','        self.detail_ns[3]+=detail_time.elapsed().as_nanos();let result=if full',1)
p.write_text(s,encoding='utf8')
s=(DEST/'src/main.rs').read_text(encoding='utf8')
s=s.replace('"candidate_cache":r.cache_info(),','"detail_seconds":V::Array(r.detail_ns.iter().map(|x|f(*x as f64/1e9)).collect()),"candidate_cache":r.cache_info(),').replace('r.phase_ns=[0;5];','r.phase_ns=[0;5];r.detail_ns=[0;4];')
(DEST/'src/profile_main.rs').write_text(s,encoding='utf8')
assert manifest=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCE.glob('*.rs')}
print('Only P86 profiling copies modified; P82 unchanged')