from common import *
p=BASE/'src/engine/features.rs';s=p.read_text(encoding='utf8')
start=s.index(' let mut ds=vec!');end=s.index(' local.push(append(prepared.capital_prefix',start)
replacement=""" // Hash each descriptor directly from borrowed pieces. Final sort/dedup is unchanged.
 let mut local=Vec::with_capacity(15+4*events.len()+prepared.endings.len());
 let emit=|local:&mut Vec<u32>,parts:&[&str]|{
  local.push(append(0xffffffff,parts));
  local.push(append(prepared.word_prefix,parts));
 };
 emit(&mut local,&["P=",final_pos]);
 emit(&mut local,&["RP=",rp]);
 emit(&mut local,&["RP_P=",rp,":",final_pos]);
 emit(&mut local,&["R=",root]);
 emit(&mut local,&["R_P=",root,":",final_pos]);
 emit(&mut local,&["SIG=",&signature]);
 let mut path_state=prefix("PATH=");
 let mut word_path_state=crc_update(prepared.word_prefix,"PATH=");
 for (j,(mid,pos)) in events.iter().enumerate(){
  if j>0{path_state=crc_update(path_state,";");word_path_state=crc_update(word_path_state,";");}
  for part in [mid.as_str(),":",pos.as_str()]{path_state=crc_update(path_state,part);word_path_state=crc_update(word_path_state,part);}
 }
 local.push(path_state^0xffffffff);local.push(word_path_state^0xffffffff);
 for (j,(mid,pos)) in events.iter().enumerate(){
  emit(&mut local,&["M=",mid,":",pos]);
  if j>0{emit(&mut local,&["MM=",&events[j-1].0,":",mid]);}
 }
"""
s=s[:start]+replacement+s[end:]
p.write_text(s,encoding='utf8')
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P95/'src/engine'/p.name))
assert changed==['features.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name!='features.rs'},a1_ranker_gate_numeric_runtime_sources_unchanged=True,weights_sha256=sha(DATA/'weights-f32.bin'),hypothesis='Compute descriptor CRCs from borrowed pieces, preserving exact finalized CRC arrays and sorted indices. No cache/model changes.'))
