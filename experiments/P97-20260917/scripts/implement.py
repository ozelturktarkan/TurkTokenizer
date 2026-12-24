from common import *
p=BASE/'src/engine/features.rs';s=p.read_text(encoding='utf8')
old=""" let mut context=Vec::new();let mut targets=vec![format!("P={final_pos}"),format!("SIG={signature}"),format!("R={root}")];targets.extend(events.iter().map(|e|format!("M={}",e.0)));
 for &(neighbor,capital) in &prepared.neighbors{
  for target in &targets{context.push(append(neighbor,&[target]));}
  if let Some(capital)=capital{context.push(append(capital,&[&signature]));}
 }
"""
new=""" // Context targets use the same bytes without allocating formatted strings.
 let mut context=Vec::new();
 for &(neighbor,capital) in &prepared.neighbors{
  context.push(append(neighbor,&["P=",final_pos]));
  context.push(append(neighbor,&["SIG=",&signature]));
  context.push(append(neighbor,&["R=",root]));
  for (mid,_) in events{context.push(append(neighbor,&["M=",mid]));}
  if let Some(capital)=capital{context.push(append(capital,&[&signature]));}
 }
"""
assert s.count(old)==1;s=s.replace(old,new);p.write_text(s,encoding='utf8')
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P96/'src/engine'/p.name))
assert changed==['features.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name!='features.rs'},a1_ranker_gate_numeric_runtime_sources_unchanged=True,weights_sha256=sha(DATA/'weights-f32.bin'),hypothesis='Avoid formatted context target String/Vec allocations; hash identical borrowed P=/SIG=/R=/M= pieces in original order. No new cache.'))
