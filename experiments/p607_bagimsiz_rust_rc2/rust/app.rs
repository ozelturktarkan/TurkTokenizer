//! Portable Windows CLI. Inference and all data loading happen in this process.
use crate::{
    assets, bpe, codec, integrity,
    json::{self, n, s, V},
    legacy, obj,
    runtime::three::Engine,
    Tokenizer,
};
use std::{
    collections::BTreeSet,
    env, fs,
    io::{self, BufRead, Write},
    path::{Path, PathBuf},
};

fn identify() -> V {
    obj!("name":s("TürkTokenizer"),"version":s(assets::VERSION),
         "engine":s("P601-Rust"),"vocabulary_size":n(codec::COUNT as usize),
         "runtime_python_required":V::Bool(false))
}

fn folder() -> io::Result<PathBuf> {
    let exe = env::current_exe()?;
    exe.parent()
        .and_then(Path::parent)
        .map(Path::to_path_buf)
        .ok_or_else(|| json::err("Paket dizini bulunamadı"))
}

fn verify(root: &Path) -> io::Result<()> {
    for (rel, expected) in assets::FILES {
        let file = root.join(rel);
        let sha = integrity::file_sha256(&file)
            .map_err(|e| io::Error::other(format!("Paket dosyası {rel} · {e}")))?;
        if sha != *expected {
            return Err(io::Error::other(format!("Dosya özeti uyuşmuyor · {rel}")));
        }
    }
    Ok(())
}

struct Session {
    current: Engine,
    old: Option<Tokenizer>,
    data: PathBuf,
    frames: BTreeSet<String>,
    plain: bpe::Bpe,
}

impl Session {
    fn open(root: &Path) -> io::Result<Self> {
        verify(root)?;
        let data = root.join("data");
        let cfg = json::parse(&fs::read_to_string(data.join("frames.json"))?)?;
        let V::Array(frames) = cfg.get("frames") else {
            return Err(json::err("frames"));
        };
        let frames = frames
            .iter()
            .map(|f| f.get("lemma").string().map(str::to_owned))
            .collect::<io::Result<_>>()?;
        let plain = bpe::Bpe::open(&data.join("bpe.bin"))?;
        let current = Engine::open(&data, &root.join("models"))?;
        Ok(Self {
            current,
            old: None,
            data,
            frames,
            plain,
        })
    }

    fn request(&mut self, req: &V, previous: bool) -> io::Result<V> {
        let op = req.get("op").string()?;
        if op == "version" {
            return Ok(identify());
        }
        if previous || matches!(op, "baseline" | "solve" | "bpe") {
            return legacy::run(req, &mut self.old, &self.data, &self.frames, &self.plain);
        }
        match op {
            "decode" => {
                let V::Array(nums) = req.get("ids") else {
                    return Err(json::err("ids dizisi gerekli"));
                };
                let ids = nums
                    .iter()
                    .map(|v| {
                        let x = v.usize()?;
                        if x >= codec::COUNT as usize {
                            return Err(json::err("ID aralık dışında"));
                        }
                        Ok(x as u32)
                    })
                    .collect::<io::Result<Vec<_>>>()?;
                Ok(obj!("text":s(self.current.decode_ids(&ids)?)))
            }
            "encode" | "analyze" => {
                let text = req.get("text").string()?;
                let mut response = self.current.analyze(text)?;
                let V::Object(ref mut fields) = response else {
                    return Err(json::err("engine"));
                };
                let mut final_result = fields.remove("P601").ok_or_else(|| json::err("P601"))?;
                let mut ids = Vec::with_capacity(final_result.get("tokens").usize()?);
                for span in final_result.get("spans").array() {
                    ids.extend_from_slice(span.get("ids").array());
                }
                if ids.len() != final_result.get("tokens").usize()? {
                    return Err(json::err("ID count"));
                }
                if op == "encode" {
                    return Ok(obj!("ids":V::Array(ids)));
                }
                final_result.set("input_ids", V::Array(ids));
                final_result.set("raw", s(text));
                final_result.set("tokenizer_version", s(assets::VERSION));
                final_result.set("engine", s("P601-Rust"));
                if req.get("audit").boolean() {
                    let parent = fields.get("P571").ok_or_else(|| json::err("P571"))?;
                    final_result.set("paths", parent.get("paths").clone());
                }
                Ok(final_result)
            }
            _ => Err(json::err("Bilinmeyen işlem")),
        }
    }
}

fn serve(mut session: Session, previous: bool) -> io::Result<()> {
    let input = io::stdin();
    let mut out = io::BufWriter::new(io::stdout().lock());
    for line in input.lock().lines() {
        let line = line?;
        let response = json::parse(line.trim_start_matches('\u{feff}'))
            .and_then(|q| session.request(&q, previous));
        let msg = match response {
            Ok(v) => obj!("ok":V::Bool(true),"result":v),
            Err(e) => obj!("ok":V::Bool(false),"error":s(e.to_string())),
        };
        writeln!(out, "{}", msg.dump())?;
        out.flush()?;
    }
    Ok(())
}

pub fn run() -> io::Result<()> {
    let args: Vec<String> = env::args().skip(1).collect();
    let op = args.first().map(String::as_str).unwrap_or("--help");
    match op {
        "--help" | "-h" => {
            println!("TürkTokenizer {}\nencode METİN | analyze METİN | decode \"[ID,...]\"\nserve | legacy | --version | --verify",assets::VERSION);
            return Ok(());
        }
        "--version" => {
            println!("{}", identify().dump());
            return Ok(());
        }
        "--check" => {
            crate::runtime::three::check()?;
            println!("OK");
            return Ok(());
        }
        "--verify" | "serve" | "legacy" if args.len() == 1 => {}
        "encode" | "analyze" | "decode" if args.len() == 2 => {}
        _ => return Err(json::err("Geçersiz komut veya argüman sayısı. --help")),
    }
    let mut session = Session::open(&folder()?)?;
    match op {
        "serve" | "legacy" => serve(session, op == "legacy"),
        "--verify" => {
            let mut v = identify();
            v.set("verified_files", n(assets::FILES.len()));
            println!("{}", v.dump());
            Ok(())
        }
        _ => {
            let req = if op == "decode" {
                obj!("op":s(op),"ids":json::parse(&args[1])?)
            } else {
                obj!("op":s(op),"text":s(&args[1]))
            };
            println!("{}", session.request(&req, false)?.dump());
            Ok(())
        }
    }
}
