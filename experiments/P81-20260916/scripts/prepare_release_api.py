import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p81_common import *
p=BASE/"src/main.rs";t=p.read_text(encoding="utf-8-sig")
t=t.replace('P81-STANDALONE-RUST-DEVELOPMENT','P81-STANDALONE-RUST-v1')
t=t.replace('let mut data=std::env::current_exe()?.parent().unwrap().parent().unwrap().join("data");', '''let executable=std::env::current_exe()?;
    let directory=executable.parent().ok_or_else(||json::err("executable directory"))?;
    let mut data=directory.ancestors().take(3).map(|p|p.join("data")).find(|p|p.join("weights-f32.bin").is_file()).unwrap_or_else(||directory.join("data"));''')
p.write_text(t,encoding="utf8")
p=BASE/"scripts/client.py";t=p.read_text(encoding="utf-8-sig").replace('cache_bytes=2097152','cache_bytes=8388608');p.write_text(t,encoding="utf8")
p=BASE/"scripts/benchmark.py";t=p.read_text(encoding="utf-8-sig").replace('cache_bytes=2097152','cache_bytes=8388608').replace('else 2097152','else 8388608');p.write_text(t,encoding="utf8")
p=BASE/"scripts/regression.py";t=p.read_text(encoding="utf-8-sig").replace('assert c.call("decode",ids=result["input_ids"])==d["text"]','assert c.call("decode",ids=result["input_ids"])==d["text"]\n   assert c.call("encode",text=d["text"])==result["input_ids"],("ID-only API",d["id"])');p.write_text(t,encoding="utf8")
