// P71 numerical component only: original P21 weights, sorted feature indices.
// Summation order inspected in NumPy v1.26.4 loops_utils.h.src (PW_BLOCKSIZE 128).
// This program does not implement candidate generation, features, A2, or encoding.
use std::fs::File;
use std::io::{self, Read, Write, BufReader, BufWriter};
use std::ffi::c_void;
const DIM: usize = 1_048_576;
const HALF: usize = DIM / 2;
#[repr(C)]
#[derive(Default)]
struct Counters {
    cb: u32, faults: u32,
    peak: usize, working: usize,
    peak_paged: usize, paged: usize, peak_nonpaged: usize, nonpaged: usize,
    commit: usize, peak_commit: usize,
}
#[link(name="kernel32")]
extern "system" {
    fn GetCurrentProcess() -> *mut c_void;
    fn K32GetProcessMemoryInfo(handle:*mut c_void, data:*mut Counters, bytes:u32) -> i32;
}
fn memory<W: Write>(out: &mut W) -> io::Result<()> {
    let mut c = Counters::default();
    c.cb = std::mem::size_of::<Counters>() as u32;
    let byte_count = c.cb;
    if unsafe { K32GetProcessMemoryInfo(GetCurrentProcess(), &mut c, byte_count) } == 0 {
        return Err(io::Error::last_os_error());
    }
    for value in [c.working, c.commit, c.peak] {
        out.write_all(&(value as u64).to_le_bytes())?;
    }
    out.flush()
}
fn pairwise(values: &[f32]) -> f32 {
    let count = values.len();
    if count < 8 {
        let mut sum = -0.0_f32;
        for &value in values { sum += value; }
        return sum;
    }
    if count > 128 {
        let middle = (count / 2) & !7;
        return pairwise(&values[..middle]) + pairwise(&values[middle..]);
    }
    let mut lanes = [0.0_f32; 8];
    lanes.copy_from_slice(&values[..8]);
    let end = count & !7;
    for block in values[8..end].chunks_exact(8) {
        for lane in 0..8 { lanes[lane] += block[lane]; }
    }
    let left = (lanes[0] + lanes[1]) + (lanes[2] + lanes[3]);
    let right = (lanes[4] + lanes[5]) + (lanes[6] + lanes[7]);
    let mut result = left + right;
    for &value in &values[end..] { result += value; }
    result
}
fn sum(values: &[f32]) -> f32 {
    // NumPy add.reduce uses its positive-zero additive identity.
    0.0_f32 + pairwise(values)
}
fn u32_input<R: Read>(input: &mut R) -> io::Result<u32> {
    let mut bytes = [0;4]; input.read_exact(&mut bytes)?;
    Ok(u32::from_le_bytes(bytes))
}
fn run() -> io::Result<()> {
    if !cfg!(target_endian="little") { return Err(io::Error::other("little endian required")); }
    let path = std::env::args_os().nth(1).ok_or_else(|| io::Error::other("weights path required"))?;
    let mut file = File::open(path)?;
    if file.metadata()?.len() != (DIM*4) as u64 { return Err(io::Error::other("weight dimensions")); }
    let mut weights = vec![0.0_f32; DIM];
    let bytes = unsafe { std::slice::from_raw_parts_mut(weights.as_mut_ptr() as *mut u8, DIM*4) };
    file.read_exact(bytes)?;
    if !weights.iter().all(|value| value.is_finite()) { return Err(io::Error::other("nonfinite weight")); }
    let stdin = io::stdin(); let stdout = io::stdout();
    let mut input = BufReader::new(stdin.lock());
    let mut output = BufWriter::new(stdout.lock());
    output.write_all(b"P71A3v1\0")?; memory(&mut output)?;
    loop {
        let count = u32_input(&mut input)?;
        if count == u32::MAX { memory(&mut output)?; break; }
        if count > 8192 { return Err(io::Error::other("feature count exceeds prototype bound")); }
        let mut values = Vec::with_capacity(count as usize);
        let mut split = 0; let mut previous = None;
        for _ in 0..count {
            let index = u32_input(&mut input)? as usize;
            if index >= DIM || previous.is_some_and(|last| index <= last) {
                return Err(io::Error::other("indices must be unique ascending and in range"));
            }
            previous = Some(index);
            if index < HALF { split += 1; }
            values.push(weights[index]);
        }
        for value in [sum(&values),sum(&values[..split]),sum(&values[split..])] {
            output.write_all(&value.to_bits().to_le_bytes())?;
        }
        output.flush()?;
    }
    Ok(())
}
fn main() {
    if let Err(error) = run() { eprintln!("P71: {error}"); std::process::exit(2); }
}


