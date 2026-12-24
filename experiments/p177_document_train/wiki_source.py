"""Fetch only the Turkish Wikipedia UD annotation shards from the CoNLL17 tar."""
from pathlib import Path
import tarfile
from urllib.request import Request, urlopen
from time import sleep

BASE = Path(__file__).resolve().parent/"material"
URL = "https://lindat.mff.cuni.cz/repository/server/api/core/bitstreams/779e7458-8881-4537-8f8c-54ac1ce49125/content"
SIZE = 29844951040


def fetch(start,length):
    req = Request(URL,headers={"Range":f"bytes={start}-{start+length-1}"})
    for attempt in range(4):
        try:
            with urlopen(req,timeout=90) as response:
                if response.headers.get("Content-Range") != f"bytes {start}-{start+length-1}/{SIZE}":
                    raise ValueError("Arşiv byte aralığı uyuşmuyor")
                result = response.read()
                if len(result) != length:
                    raise IOError("Eksik arşiv aralığı")
                return result
        except OSError:
            if attempt == 3:
                raise
            sleep(1+attempt)


if __name__ == "__main__":
    offset = 0
    while offset+512 <= SIZE:
        header = fetch(offset,512)
        if not any(header):
            break
        entry = tarfile.TarInfo.frombuf(header,"utf8","strict")
        offset += 512
        if entry.name.startswith("Turkish/tr-") and "wiki" in entry.name.lower() and entry.name.endswith(".conllu.xz"):
            target = BASE/Path(entry.name).name
            if not target.exists() or target.stat().st_size != entry.size:
                print(entry.name,entry.size,flush=True)
                tmp = target.with_suffix(".part")
                with tmp.open("wb") as out:
                    for n in range(0,entry.size,8*1024**2):
                        out.write(fetch(offset+n,min(8*1024**2,entry.size-n)))
                tmp.replace(target)
        offset += ((entry.size+511)//512)*512
    print("Wikipedia arşiv taraması tamamlandı",flush=True)
