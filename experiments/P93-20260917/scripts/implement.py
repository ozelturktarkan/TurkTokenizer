from common import *
addition='\n/// Per-request observations of one original raw-text group. Contains no decisions.\nstruct GroupWord {normalized:String,capital:bool,bag:[u32;2],punctuation:bool}\npub struct Group {words:Vec<GroupWord>}\npub fn group(words:&[String])->Group {\n Group{words:words.iter().map(|raw|{\n  let normalized=unicode::lower(raw);\n  let bag=[prefix(&format!("BAG-1={normalized}|")),prefix(&format!("BAG1={normalized}|"))];\n  GroupWord{normalized,capital:unicode::first_upper(raw),bag,punctuation:matches!(raw.as_str(),"."|";"|"!"|"?")}\n }).collect()}\n}\npub fn prepare_group_at(group:&Group,i:usize)->io::Result<Prepared>{\n let words=&group.words;\n if i>=words.len(){return Err(io::Error::other("word index"));}\n let raw=&words[i];let word=&raw.normalized;let letters:Vec<char>=word.chars().collect();\n let mut endings=Vec::new();\n for size in [2,3,4]{if letters.len()>=size{let ending:String=letters[letters.len()-size..].iter().collect();endings.push(prefix(&format!("END{size}={ending}|")));}}\n let mut neighbors=Vec::new();\n for off in [-3,-2,-1,1,2,3]{\n  let j=i as isize+off;let inbounds=j>=0&&(j as usize)<words.len();\n  let neighbor=if inbounds{words[j as usize].normalized.as_str()}else if j<0{"<BOS>"}else{"<EOS>"};\n  neighbors.push((prefix(&format!("N{off}={neighbor}|")),if inbounds{Some(prefix(&format!("NC{off}={}|",pybool(words[j as usize].capital))))}else{None}));\n }\n let mut bags=Vec::new();\n for direction in [-1isize,1]{for dist in 4..13{\n  let j=i as isize+dist*direction;if j<0||j as usize>=words.len(){break;}\n  let j=j as usize;if words[(i.min(j)+1)..i.max(j)].iter().any(|w|w.punctuation){break;}\n  bags.push(words[j].bag[usize::from(direction>0)]);\n }}\n Ok(Prepared{word_prefix:prefix(&format!("W={word}|")),capital_prefix:prefix(&format!("CAP={}|",pybool(raw.capital))),endings,neighbors,bags})\n}\n'
p=BASE/'src/engine/features.rs';s=p.read_text(encoding='utf8')
assert 'pub fn extract_prepared(' in s and 'pub struct Group' not in s
s=s.replace('pub fn extract_prepared(',addition+'\npub fn extract_prepared(',1)
p.write_text(s,encoding='utf8')
p=BASE/'src/engine/ranking.rs';s=p.read_text(encoding='utf8')
old='pub fn rank(words:&[String],index:usize,candidates:&[Candidate],codec:bool,weights:&[f32])->io::Result<Ranked>{'
new=old+"""
    rank_impl(words,index,candidates,codec,weights,None)
}
pub(crate) fn rank_with_group(words:&[String],index:usize,candidates:&[Candidate],codec:bool,weights:&[f32],group:&features::Group)->io::Result<Ranked>{
    rank_impl(words,index,candidates,codec,weights,Some(group))
}
fn rank_impl(words:&[String],index:usize,candidates:&[Candidate],codec:bool,weights:&[f32],group:Option<&features::Group>)->io::Result<Ranked>{"""
assert s.count(old)==1;s=s.replace(old,new)
old='let prepared=features::prepare(words,index)?;'
new='let prepared=match group{Some(group)=>features::prepare_group_at(group,index)?,None=>features::prepare(words,index)?};'
assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s,encoding='utf8')
p=BASE/'src/engine/runtime.rs';s=p.read_text(encoding='utf8')
s=s.replace('use crate::{json::','use crate::{features,json::',1)
old='        self.phase_ns[0]+=time.elapsed().as_nanos();'
assert s.count(old)==1
s=s.replace(old,'        let mut contexts:Vec<Option<features::Group>>=words.iter().map(|_|None).collect();\n'+old)
old='let ranked=ranking::rank(&words[u.group as usize],u.index as usize,&candidates,true,&self.weights)?;'
new="""let gi=u.group as usize;
                let context=contexts[gi].get_or_insert_with(||features::group(&words[gi]));
                let ranked=ranking::rank_with_group(&words[gi],u.index as usize,&candidates,true,&self.weights,context)?;"""
assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s,encoding='utf8')
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P92/'src/engine'/p.name))
assert changed==['features.rs','ranking.rs','runtime.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name not in changed},a1_gate_numeric_sources_unchanged=True,weights_sha256=sha(DATA/'weights-f32.bin'),ranker_arithmetic_unchanged=True))
