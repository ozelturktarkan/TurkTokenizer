//! Bounded read-only page cache for immutable, hash-verified model files.
//! Seeks update a logical cursor; only a missing 4 KiB page touches the OS.
use std::{
    fs::File,
    io::{self, Read, Seek, SeekFrom},
    path::Path,
};
const PAGE_BYTES: usize = 4096;
const MAX_PAGES: usize = 8;
struct Page {
    start: u64,
    valid: usize,
    touched: u64,
    bytes: Box<[u8; PAGE_BYTES]>,
}
pub struct PagedFile {
    file: File,
    length: u64,
    position: u64,
    pages: Vec<Page>,
    clock: u64,
}
impl PagedFile {
    pub fn open(path: &Path) -> io::Result<Self> {
        let file = File::open(path)?;
        let length = file.metadata()?.len();
        Ok(Self { file, length, position: 0, pages: Vec::with_capacity(MAX_PAGES), clock: 0 })
    }
    pub fn len(&self) -> u64 { self.length }
    fn page(&mut self, start: u64) -> io::Result<usize> {
        self.clock = self.clock.saturating_add(1);
        if let Some(index) = self.pages.iter().position(|page| page.start == start) {
            self.pages[index].touched = self.clock;
            return Ok(index);
        }
        let index = if self.pages.len() < MAX_PAGES {
            self.pages.push(Page { start: u64::MAX, valid: 0, touched: 0, bytes: Box::new([0; PAGE_BYTES]) });
            self.pages.len() - 1
        } else {
            self.pages.iter().enumerate().min_by_key(|(_, page)| page.touched).unwrap().0
        };
        // Invalidate before I/O: a failed read must never expose an old page as new data.
        let page = &mut self.pages[index];
        page.start = u64::MAX;
        page.valid = 0;
        let valid = (self.length - start).min(PAGE_BYTES as u64) as usize;
        self.file.seek(SeekFrom::Start(start))?;
        self.file.read_exact(&mut page.bytes[..valid])?;
        page.start = start;
        page.valid = valid;
        page.touched = self.clock;
        Ok(index)
    }
}
impl Read for PagedFile {
    fn read(&mut self, output: &mut [u8]) -> io::Result<usize> {
        let mut copied = 0;
        while copied < output.len() && self.position < self.length {
            let start = self.position / PAGE_BYTES as u64 * PAGE_BYTES as u64;
            let index = self.page(start)?;
            let page = &self.pages[index];
            let offset = (self.position - start) as usize;
            let count = (page.valid - offset).min(output.len() - copied);
            output[copied..copied + count].copy_from_slice(&page.bytes[offset..offset + count]);
            copied += count;
            self.position += count as u64;
        }
        Ok(copied)
    }
}
impl Seek for PagedFile {
    fn seek(&mut self, from: SeekFrom) -> io::Result<u64> {
        let position = match from {
            SeekFrom::Start(value) => value,
            SeekFrom::Current(delta) => self.position.checked_add_signed(delta)
                .ok_or_else(|| io::Error::new(io::ErrorKind::InvalidInput, "seek outside u64 range"))?,
            SeekFrom::End(delta) => self.length.checked_add_signed(delta)
                .ok_or_else(|| io::Error::new(io::ErrorKind::InvalidInput, "seek outside u64 range"))?,
        };
        self.position = position;
        Ok(position)
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Write;
    #[test]
    fn reads_match_file_across_pages_evictions_and_eof() -> io::Result<()> {
        let root = std::env::var_os("P82_TEST_DIR").expect("set P82_TEST_DIR on V");
        let path = Path::new(&root).join(format!("paged-reader-{}.bin",std::process::id()));
        let bytes: Vec<u8> = (0..(PAGE_BYTES * 67 + 13)).map(|i| ((i * 131 + i / 11) % 251) as u8).collect();
        File::options().write(true).create_new(true).open(&path)?.write_all(&bytes)?;
        let mut reader = PagedFile::open(&path)?;
        let mut original = File::open(&path)?;
        let mut state = 827516_u64;
        for i in 0..12000 {
            state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
            let position = match i % 5 {
                0 => PAGE_BYTES as u64 - 3,
                1 => bytes.len() as u64 - 7,
                _ => state % (bytes.len() as u64 + 100),
            };
            let length = (state >> 32) as usize % (PAGE_BYTES * 3 + 1);
            reader.seek(SeekFrom::Start(position))?;
            original.seek(SeekFrom::Start(position))?;
            let mut a = vec![0; length];
            let mut b = vec![0; length];
            let na = reader.read(&mut a)?;
            let mut nb = 0;
            while nb < b.len() {
                let n = original.read(&mut b[nb..])?;
                if n == 0 { break; }
                nb += n;
            }
            assert_eq!(na, nb);
            assert_eq!(&a[..na], &b[..nb]);
            assert!(reader.pages.len() <= MAX_PAGES);
        }
        assert_eq!(reader.seek(SeekFrom::End(-3))?, bytes.len() as u64 - 3);
        let mut last = Vec::new();
        reader.read_to_end(&mut last)?;
        assert_eq!(last, bytes[bytes.len()-3..]);
        reader.seek(SeekFrom::Start(0))?;
        assert!(reader.seek(SeekFrom::Current(-1)).is_err());
        assert_eq!(reader.stream_position()?,0);
        reader.seek(SeekFrom::Start(u64::MAX))?;
        assert!(reader.seek(SeekFrom::Current(1)).is_err());
        assert_eq!(reader.read(&mut [0; 1])?,0);
        reader.seek(SeekFrom::Start(0))?;
        assert_eq!(reader.read(&mut [])?,0);
        Ok(())
    }
}
