from common import *
p=BASE/'src/engine/runtime.rs';s=p.read_text(encoding='utf8')
def change(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
change('let mut selected_prepared:Option<(Arc<Prepared>,usize)>=None;','let mut selected_prepared:Option<(Arc<Prepared>,usize)>=None;\n            let mut accepted=false;')
change('chosen=if full||audit {paths[selected].clone()}else{V::Null};let score=', 'if full||audit {\n                    chosen=paths[selected].clone();let score=')
change('if full||audit { decision=obj!(', 'decision=obj!(')
change('evidence:Some(ranked.evidence.clone())','evidence:Some(ranked.evidence)')
change('                ad=admission(&a);','                accepted=a.accepted;\n                if full||audit {ad=admission(&a);}')
change('                let reason=["P20_SINGLE_WORD_BOUNDARY"', '                if b.reason!=0 {accepted=false;}\n                if full||audit {\n                let reason=["P20_SINGLE_WORD_BOUNDARY"')
change('                self.phase_ns[3]+=time.elapsed().as_nanos();','                }\n                self.phase_ns[3]+=time.elapsed().as_nanos();')
change('let time=Instant::now();let accepted=ad.get("accepted").boolean();let first=ids.len();','let time=Instant::now();let first=ids.len();')
p.write_text(s,encoding='utf8')
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P93/'src/engine'/p.name))
assert changed==['runtime.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name!='runtime.rs'},a1_ranker_gate_features_numeric_sources_unchanged=True,weights_sha256=sha(DATA/'weights-f32.bin'),hypothesis='Skip unused decision/evidence/conflict/admission/boundary JSON in encode-only; move rank evidence into gate request rather than cloning. No decision/result memoization.'))
