from pathlib import Path
B=Path(__file__).resolve().parents[1];P=B.parent/"P75-20260915"
s=(P/"scripts/p75_support.py").read_text(encoding="utf8")
s=s.replace('P74=BASE.parent/"P74-20260915"','P74=BASE.parent/"P74-20260915";P75=BASE.parent/"P75-20260915"')
s=s.replace('("P74",P74,"files_sha256")','("P74",P74,"files_sha256"),("P75",P75,"files_sha256")')
s=s.replace('a23_plan_v1.exe','a1_lexicon_v1.exe').replace('P75A23v1','P76A23v1')
s=s.replace('str(P74/"data")],','str(P74/"data"),str(BASE/"data")],')
s=s.replace('protected=0)','protected=0,lex_lookup=0,lex_seeds=0,lex_variants=0)')
s=s.replace('read(BASE/"data/kinds.json")','read(P75/"data/kinds.json")')
s=s.replace('Python A1, JSON preference serialization','A1 lexicon reads, seed selection and entry admission now run natively. Python A1 transitions/search/projection/replay, JSON preference serialization')
(B/"scripts/p76_support.py").write_text(s,encoding="utf8")
s=(P/"scripts/bridge.py").read_text(encoding="utf8").replace('from p75_support import *','from p76_support import *').replace('def install(m,c):','def install_previous(m,c):')
(B/"scripts/bridge.py").write_text(s,encoding="utf8")
s=(P/"src/main.rs").read_text(encoding="utf8")
s='mod lexicon;\n'+s
s=s.replace('args.len()!=4','args.len()!=5').replace('P75A23v1','P76A23v1').replace('P75:','P76:')
s=s.replace('let stdin=io::stdin();','let mut lex=lexicon::Store::open(Path::new(&args[4]))?;let stdin=io::stdin();')
s=s.replace('_=>return Err(io::Error::other("unknown command"))','20..=22=>lexicon::command(cmd,&mut input,&mut out,&mut lex)?,_=>return Err(io::Error::other("unknown command"))')
(B/"src/main.rs").write_text(s,encoding="utf8")