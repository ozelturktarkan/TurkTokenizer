from common import *
p=BASE/'src/engine/runtime.rs';original=p.read_text(encoding='utf8');dest=BASE/'src/prototype_physical';dest.mkdir();(dest/'runtime.rs').write_text(original,encoding='utf8');s=original

def one(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
one('candidates:Vec<Candidate>,physical:Vec<Vec<Part>>,search_complete:bool','candidates:Vec<Candidate>,search_complete:bool')
one('let mut candidates=Vec::with_capacity(paths.len());let mut physical=Vec::with_capacity(paths.len());','let mut candidates=Vec::with_capacity(paths.len());')
one('forced:None});physical.push(pp);','forced:None});')
one('+candidates.iter().map(|c|c.key.capacity()+c.preference.capacity()+c.first_surface.capacity()+c.lexeme_id.capacity()).sum::<usize>()\n            +physical.capacity()*std::mem::size_of::<Vec<Part>>()\n            +physical.iter().map(|pp|pp.capacity()*std::mem::size_of::<Part>()+pp.iter().map(|p|p.kind.capacity()+p.key.capacity()+p.surface.capacity()).sum::<usize>()).sum::<usize>();','+candidates.iter().map(|c|c.key.capacity()+c.preference.capacity()+c.first_surface.capacity()+c.lexeme_id.capacity()).sum::<usize>();')
one('Arc::new(Prepared{candidates,physical,search_complete})','Arc::new(Prepared{candidates,search_complete})')
one('fn parts(p:&V)->Vec<Part>{p.get("parts").array().iter()', 'fn parts(p:&V)->Vec<Part>{parts_array(p.get("parts").array())}\nfn parts_array(values:&[V])->Vec<Part>{values.iter()')
s=s.replace('selected_parts','selected_prepared')
one('self.codec.encode_path(&prepared.physical[*index],raw.as_bytes())?.map_err(|_|json::err("P11_MORPH_ROUNDTRIP"))?', '''// preference already stores the exact JSON array of physical parts.
                // Parse only the selected accepted path; full/audit uses its original V.
                let pp=if full||audit{parts(&chosen)}else{
                    let stored=json::parse(&prepared.candidates[*index].preference)?;parts_array(stored.array())
                };
                self.codec.encode_path(&pp,raw.as_bytes())?.map_err(|_|json::err("P11_MORPH_ROUNDTRIP"))?''')
p.write_text(s,encoding='utf8')
write(BASE/'results/pre-timing-design-refinement.json',dict(status='FROZEN_BEFORE_ANY_P92_BUILD_OR_TIMING',original_prototype_sha256=sha(dest/'runtime.rs'),final_source_sha256=sha(p),reason='Candidate.preference is already a lossless JSON representation of physical parts. Reuse it for the selected accepted path instead of retaining duplicate Part vectors.',retained_new_field='search_complete plus struct padding; no duplicate physical Part cache',old_prototype_never_built=True))
print('Selected-path JSON reuse; duplicate physical cache removed before build')
