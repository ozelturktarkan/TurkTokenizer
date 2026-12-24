"""Independent, explicit transitive frames in the original Turkish article TRAIN text."""
from collections import Counter
import gzip
import re
import unicodedata

from experiments.p177_document_train.sources import ACC,MAT,compact,examples,lower,sentence_key

# Both a licensed lexical object and a matching active transitive verb are
# required. A preceding bare nominal can be a compound modifier and is vetoed.
FRAMES=[
    ("ödülü/ödül maçı/maç savaşı/savaş seçimi/seçim yarışı/yarış unvanı/unvan madalyayı/madalya",
     r"kazan(?:dı|arak|an|mayı)|kaybet(?:ti|miş)|elde etti"),
    ("filmi/film diziyi/dizi belgeseli/belgesel oyunu/oyun",
     r"yönet(?:ti|en|miş)|çek(?:ti|en|miş)|sahneledi|yazdı|tamamladı"),
    ("albümü/albüm kitabı/kitap eseri/eser romanı/roman metni/metin şiiri/şiir makaleyi/makale",
     r"yay[ıi]mlad[ıi]|yayınladı|yazdı|tamamladı|çevirdi|okudu|besteledi"),
    ("rolü/rol karakteri/karakter bölümü/bölüm",r"oynadı|canlandırdı|seslendirdi|tamamladı"),
    ("şirketi/şirket kulübü/kulüp örgütü/örgüt sistemi/sistem tesisi/tesis köyü/köy şehri/şehir",
     r"kurdu|kurarak|kuran|sattı|satın aldı|ziyaret etti|terk etti"),
    ("kanunu/kanun yasayı/yasa kararı/karar teklifi/teklif öneriyi/öneri anlaşmayı/anlaşma metni/metin",
     r"kabul etti|onayladı|reddetti|imzaladı|sundu"),
    ("görevi/görev işi/iş projeyi/proje sözleşmeyi/sözleşme programı/program",
     r"üstlendi|bıraktı|tamamladı|yürüttü|başlattı|sürdürdü"),
    ("topu/top golü/gol sayıyı/sayı puanı/puan",r"attı|kaydetti|aldı|kazandı"),
    ("dili/dil yöntemi/yöntem sistemi/sistem tekniği/teknik terimi/terim ismi/isim adı/ad",
     r"kullandı|kullanan|kullanarak|öğrendi|benimsedi|değiştirdi")
]
LEX={}
PARTS=[]
for nouns,verbs in FRAMES:
    pairs=dict(x.split("/") for x in nouns.split())
    LEX.update(pairs)
    PARTS.append(r"(?:"+"|".join(pairs)+r")\s+(?:"+verbs+r")")
RE=re.compile(r"(?<!\w)(?:"+"|".join(PARTS)+r")(?!\w)",re.I)
LEFT=re.compile(r"(?:^|[.!?;:]|\b(?:bu|şu|ardından|sonra|önce|sonunda|yeniden|tekrar|nihayet))\s*$",re.I)


def scan():
    import pyarrow.parquet as pq
    out=MAT/"evidence/wiki-active-objects.jsonl.gz"
    counts=Counter()
    with gzip.open(out.with_suffix(".part"),"wt",encoding="utf8",compresslevel=1) as dest:
        for path in sorted(MAT.glob("wiki-*.parquet")):
            for batch in pq.ParquetFile(path).iter_batches(columns=["id","title","text"],batch_size=128):
                for art in batch.to_pylist():
                    matches=list(RE.finditer(art["text"]))
                    if not matches:
                        continue
                    doc="wiki:"+sentence_key(unicodedata.normalize("NFC",art["title"].replace("_"," ")))
                    for m in matches:
                        before=art["text"][:m.start()]
                        if not LEFT.search(before[-100:]):
                            continue
                        lo=max(before.rfind(char) for char in ".!?\n")+1
                        end=re.search(r"[.!?\n]",art["text"][m.end():])
                        hi=m.end()+end.end() if end else len(art["text"])
                        text=art["text"][lo:hi]
                        raw=m[0].split()[0]
                        lemma=LEX.get(lower(raw))
                        if lemma is None:
                            continue
                        target=(m.start()-lo,raw,lemma,ACC,"wiki_explicit_transitive_frame","Sing")
                        for row in examples(text,[target],doc,f"20231101/{art['id']}/{lo}"):
                            dest.write(compact(row)+"\n")
                            counts[path.name]+=1
    out.with_suffix(".part").replace(out)
    print(dict(counts),flush=True)


if __name__=="__main__":
    scan()
