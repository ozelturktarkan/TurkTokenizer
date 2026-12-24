from pathlib import Path
DEST=Path('V:/TurkTokenizer/Deneyler/P86-20260916');P85=DEST.parent/'P85-20260916'
s=(P85/'scripts/common.py').read_text(encoding='utf8').replace('DATA=P81/"data"','P85=BASE.parent/"P85-20260916"\nDATA=P81/"data"')
s=s.replace('def __init__(self):\n  self.p=subprocess.Popen([str(BASE/"bin/word.exe"),str(DATA),str(P83/"data/kinds.bin"),str(P84/"data/bpe.bin")]', 'def __init__(self,executable="baseline.exe",cache_limit=4194304):\n  self.p=subprocess.Popen([str(BASE/"bin"/executable),str(DATA),str(P83/"data/kinds.bin"),str(P84/"data/bpe.bin"),str(cache_limit)]')
(DEST/'scripts/common.py').write_text(s,encoding='utf8')
s=(P85/'src/main.rs').read_text(encoding='utf8').replace('mod word;','#[path="../../P85-20260916/src/word.rs"]mod word;')
s=s.replace('data:&Path)->io::Result<V>','data:&Path,cache_limit:usize)->io::Result<V>')
s=s.replace('(op=="encode"||op=="analyze")','matches!(op,"encode"|"analyze"|"audit"|"raw_encode"|"candidates"|"init")').replace('Tokenizer::open(data,4194304)','Tokenizer::open(data,cache_limit)')
s=s.replace(' match op{',''' match op{
 "init"=>Ok(f(rt.as_ref().unwrap().load_seconds)),
 "stats"=>Ok(rt.as_ref().map_or(V::Null,|r|obj!("phase_seconds":V::Array(r.phase_ns.iter().map(|x|f(*x as f64/1e9)).collect()),"candidate_cache":r.cache_info(),"load_seconds":f(r.load_seconds)))),
 "reset_profile"=>{if let Some(r)=rt.as_mut(){r.phase_ns=[0;5];}Ok(V::Null)},
 "clear_cache"=>{if let Some(r)=rt.as_mut(){r.clear_cache();}Ok(V::Null)},
 "raw_encode"=>Ok(iv(&rt.as_mut().unwrap().encode(v.get("text").string()?)?)),
 "candidates"=>rt.as_mut().unwrap().candidates(v.get("text").string()?),
 "audit"=>{let(a,t)=rt.as_mut().unwrap().analyze(v.get("text").string()?,true)?;Ok(obj!("analysis":a,"trace":t))},''',1)
s=s.replace('if args.len()!=4','if args.len()!=5').replace('P84_BPE"','P84_BPE CACHE_LIMIT"')
s=s.replace(' let data=Path::new(&args[1]);',' let cache_limit=args[4].parse::<usize>().map_err(|_|json::err("cache limit"))?;let data=Path::new(&args[1]);')
s=s.replace('&mut rt,data));','&mut rt,data,cache_limit));')
(DEST/'src/main.rs').write_text(s,encoding='utf8')
print('P86 harness ready')