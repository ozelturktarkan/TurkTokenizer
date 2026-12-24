"""Read public Turkish parliamentary sittings, one worker per document."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p177_document_train.sources import MAT, scan_document, unpack


if __name__ == "__main__":
    unpack()
    files = sorted((MAT/"conllu").glob("*.conllu"))
    (MAT/"evidence").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=6) as workers:
        total = 0
        for i,n in enumerate(workers.map(scan_document,files),1):
            total += n
            if i == 1 or i % 75 == 0 or i == len(files):
                print(i,len(files),total,flush=True)
    if not total:
        raise ValueError("ParlaMint biçimi veya hizalaması doğrulanamadı")
