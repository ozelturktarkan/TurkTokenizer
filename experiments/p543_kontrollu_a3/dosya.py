"""Aynı dizinde atomik yayın. Geçici Windows paylaşım hatalarını beklet."""
from contextlib import suppress
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import sleep


def atomic(path, value):
    data = value.encode("utf8") if isinstance(value, str) else value
    # Her yazıcı kendi geçici dosyasını kapattıktan sonra değiştirir.
    temp = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix=path.name+".", suffix=".tmp", delete=False) as f:
            temp = Path(f.name)
            f.write(data)
        for delay in (0.03, 0.06, 0.12, 0.24, 0.48, 0.75, 1.0, None):
            try:
                temp.replace(path)
                temp = None
                return
            except OSError as exc:
                if delay is None or getattr(exc, "winerror", None) not in (5, 32, 33):
                    raise
                sleep(delay)
    finally:
        if temp is not None:
            with suppress(OSError):
                temp.unlink(missing_ok=True)


def save(path, obj):
    atomic(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def progress(out, here, status):
    """Bir ilerleme dosyasındaki hata diğer kopyayı veya ölçümü engellemez."""
    written = False
    for folder in (out, here):
        try:
            save(folder / "status.json", status)
            written = True
        except OSError as exc:
            print(f"P543 · Durum yazılamadı ({folder}): {exc}", flush=True)
    if not written:
        print(f"P543 · Günlükteki durum {status['state']} · {status['message']}", flush=True)


import csv
import hashlib
import gzip
import io

def digest(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp,"sha256").hexdigest()

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def stream(path):
    with gzip.open(path,"rb") as fp:
        for line in fp:
            yield json.loads(line)

def table(path):
    with path.open(encoding="utf-8-sig",newline="") as fp:
        return list(csv.DictReader(fp,delimiter="\t"))

def export(path,rows):
    rows=iter(rows)
    first=next(rows)
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=list(first),delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerow(first)
    writer.writerows(rows)
    atomic(path,buf.getvalue().encode("utf-8-sig"))

def require(ok,msg):
    if not ok:
        raise ValueError(str(msg))
