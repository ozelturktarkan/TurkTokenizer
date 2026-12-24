from common import *
p=BASE/'src/engine/features.rs';s=p.read_text(encoding='utf8')
old_sig='pub fn extract_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->io::Result<(Vec<u32>,Vec<u32>,Vec<u32>)>{'
new_sig='fn raw_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->(Vec<u32>,Vec<u32>){'
assert s.count(old_sig)==1;s=s.replace(old_sig,new_sig)
tail=""" let local=unique(local);let context=unique(context);let mut indices=unique(local.iter().map(|x|x%524288).collect());
 indices.extend(unique(context.iter().map(|x|524288+x%524288).collect()));
 Ok((local,context,indices))
}"""
replacement=""" (local,context)
}
/// Preserve full CRC arrays for callers that request them.
pub fn extract_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->io::Result<(Vec<u32>,Vec<u32>,Vec<u32>)>{
 let(local,context)=raw_prepared(prepared,parsed);
 let local=unique(local);let context=unique(context);let mut indices=unique(local.iter().map(|x|x%524288).collect());
 indices.extend(unique(context.iter().map(|x|524288+x%524288).collect()));
 Ok((local,context,indices))
}
/// Dedup after projection preserves the set, including CRC bucket collisions.
/// Disjoint local/context ranges and their sorted order preserve f32 sum order.
pub(crate) fn project_indices(mut local:Vec<u32>,mut context:Vec<u32>)->Vec<u32>{
 for x in &mut local{*x%=524288;}
 for x in &mut context{*x=524288+*x%524288;}
 let mut indices=unique(local);indices.extend(unique(context));indices
}
pub(crate) fn indices_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->io::Result<Vec<u32>>{
 let(local,context)=raw_prepared(prepared,parsed);Ok(project_indices(local,context))
}"""
assert s.count(tail)==1;s=s.replace(tail,replacement);p.write_text(s,encoding='utf8')
p=BASE/'src/engine/ranking.rs';s=p.read_text(encoding='utf8')
old='let(_,_,ids)=features::extract_prepared(&prepared,&parsed)?;'
new='let ids=features::indices_prepared(&prepared,&parsed)?;'
assert s.count(old)==1;s=s.replace(old,new);p.write_text(s,encoding='utf8')
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P97/'src/engine'/p.name))
assert changed==['features.rs','ranking.rs']
old_rank=(P97/'src/engine/ranking.rs').read_text(encoding='utf8')
assert s.replace(new,old)==old_rank
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name not in changed},ranking_only_call_site_changed=True,a1_gate_numeric_runtime_sources_unchanged=True,weights_sha256=sha(DATA/'weights-f32.bin'),hypothesis='Ranking requests sorted unique bucket indices directly. Full CRC API is preserved with shared raw generation. Project/dedup commutes with pre-dedup; local/context ranges remain separate and f32 operation order unchanged. No new cache.'))
