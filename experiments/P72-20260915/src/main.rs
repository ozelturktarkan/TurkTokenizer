mod unicode;
mod features;
mod numeric;
use std::fs::File;
use std::io::{self,Read,Write,BufReader,BufWriter};
use std::ffi::c_void;
#[repr(C)]
#[derive(Default)]
struct Counters {cb:u32,faults:u32,peak:usize,working:usize,peak_paged:usize,paged:usize,peak_nonpaged:usize,nonpaged:usize,commit:usize,peak_commit:usize}
#[link(name="kernel32")]
extern "system" {fn GetCurrentProcess()->*mut c_void;fn K32GetProcessMemoryInfo(handle:*mut c_void,data:*mut Counters,bytes:u32)->i32;}
fn memory<W:Write>(out:&mut W)->io::Result<()>{
    let mut c=Counters::default();c.cb=std::mem::size_of::<Counters>()as u32;let size=c.cb;
    if unsafe{K32GetProcessMemoryInfo(GetCurrentProcess(),&mut c,size)}==0{return Err(io::Error::last_os_error());}
    for n in [c.working,c.commit,c.peak]{out.write_all(&(n as u64).to_le_bytes())?;}out.flush()
}
fn uint<R:Read>(r:&mut R)->io::Result<u32>{let mut b=[0;4];r.read_exact(&mut b)?;Ok(u32::from_le_bytes(b))}
fn text<R:Read>(r:&mut R)->io::Result<String>{
    let n=uint(r)? as usize;if n>16*1024*1024{return Err(io::Error::other("prototype frame bound"));}
    let mut b=vec![0;n];r.read_exact(&mut b)?;String::from_utf8(b).map_err(|_|io::Error::other("invalid utf8"))
}
fn send_text<W:Write>(w:&mut W,s:&str)->io::Result<()>{w.write_all(&(s.len()as u32).to_le_bytes())?;w.write_all(s.as_bytes())}
fn send_vec<W:Write>(w:&mut W,v:&[u32])->io::Result<()>{w.write_all(&(v.len()as u32).to_le_bytes())?;for n in v{w.write_all(&n.to_le_bytes())?;}Ok(())}
fn run()->io::Result<()>{
    if !cfg!(target_endian="little"){return Err(io::Error::other("little endian required"));}
    let path=std::env::args_os().nth(1).ok_or_else(||io::Error::other("weights path required"))?;
    let mut file=File::open(path)?;if file.metadata()?.len()!=4194304{return Err(io::Error::other("weights dimensions"));}
    let mut weights=vec![0.0_f32;1048576];let bytes=unsafe{std::slice::from_raw_parts_mut(weights.as_mut_ptr()as *mut u8,4194304)};file.read_exact(bytes)?;
    if !weights.iter().all(|v|v.is_finite()){return Err(io::Error::other("nonfinite weights"));}
    let stdin=io::stdin();let stdout=io::stdout();let mut input=BufReader::new(stdin.lock());let mut output=BufWriter::new(stdout.lock());
    output.write_all(b"P72Fv1\0\0")?;memory(&mut output)?;
    loop{
        match uint(&mut input)?{
            u32::MAX=>{memory(&mut output)?;break;},
            1=>{
                let count=uint(&mut input)?;if count>4096{return Err(io::Error::other("normalization batch bound"));}
                let mut raw=Vec::new();for _ in 0..count{raw.push(text(&mut input)?);}
                for s in &raw{send_text(&mut output,&unicode::lower(s))?;output.write_all(&[unicode::first_upper(s)as u8])?;}
                output.flush()?;
            },
            2=>{
                let count=uint(&mut input)? as usize;let index=uint(&mut input)? as usize;let paths=uint(&mut input)? as usize;
                if count>100000 || paths>100000{return Err(io::Error::other("prototype batch bound"));}
                let mut words=Vec::with_capacity(count);for _ in 0..count{words.push(text(&mut input)?);}
                let mut keys=Vec::with_capacity(paths);for _ in 0..paths{keys.push(text(&mut input)?);}
                for key in &keys{
                    let (local,context,ids)=features::extract(&words,index,key)?;
                    send_vec(&mut output,&local)?;send_vec(&mut output,&context)?;send_vec(&mut output,&ids)?;
                    let values:Vec<f32>=ids.iter().map(|&x|weights[x as usize]).collect();
                    let split=ids.partition_point(|&x|x<524288);
                    for v in [numeric::sum(&values),numeric::sum(&values[..split]),numeric::sum(&values[split..])]{output.write_all(&v.to_bits().to_le_bytes())?;}
                }output.flush()?;
            },
            _=>return Err(io::Error::other("unknown command"))
        }
    }Ok(())
}
fn main(){if let Err(e)=run(){eprintln!("P72: {e}");std::process::exit(2);}}
