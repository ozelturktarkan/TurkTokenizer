// One UTF-8 JSON string per line. No file names, labels or reference spans in requests.
fn main() -> std::io::Result<()> {
    use std::{
        env,
        io::{self, BufRead, Write},
        path::PathBuf,
    };
    let args: Vec<PathBuf> = env::args_os().skip(1).map(PathBuf::from).collect();
    if args.len() == 1 && args[0] == PathBuf::from("--check") {
        return runtime::three::check();
    }
    if args.len() != 2 {
        return Err(json::err("usage: p604 DATA MODELS"));
    }
    let mut engine = runtime::three::Engine::open(&args[0], &args[1])?;
    let input = io::stdin();
    let mut out = io::BufWriter::new(io::stdout().lock());
    for line in input.lock().lines() {
        let text = json::parse(&line?)?;
        let response = engine.analyze(text.string()?)?;
        writeln!(out, "{}", response.dump())?;
        out.flush()?;
    }
    Ok(())
}
