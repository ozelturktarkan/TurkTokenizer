"""Build a paired cache from recorded P185 prefix emissions, without re-running a selector."""
from collections import Counter
import gzip
import json
from pathlib import Path

from experiments.p198_input_lm import data
from experiments.p200_fresh_docs.pilot import P198, read_news
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
MODEL = ROOT / "experiments/p145_ufakzeka/model"
P200 = ROOT / "experiments/p200_fresh_docs/runs/20261206T044450259676Z"
NATIVE = 40960
PAD = 40947
ARMS = ("plain", "hybrid")
SEEDS = (201, 202, 203)
CACHE = BASE / "aligned.jsonl.gz"


def source_rows():
    yield from data.records(P198 / "pairs.jsonl.gz")
    for raw, ids in zip(read_news(), data.read(P200/"encoded-news.json"), strict=True):
        if any(raw[k] != ids[k] for k in ("id", "doc", "target")):
            raise ValueError("P200 dış haber ve önbellek kimlikleri farklı")
        yield dict(raw, split="news", P185=ids["P185"])


def native_tools():
    from tokenizers import Tokenizer
    from transformers.models.gpt2.tokenization_gpt2 import bytes_to_unicode
    tok = Tokenizer.from_file(str(MODEL/"tokenizer.json"))
    decoder = {c:b for b,c in bytes_to_unicode().items()}
    extras = tok.get_added_tokens_decoder()
    pieces = [extras[i].content.encode() if i in extras else bytes(decoder[c] for c in tok.id_to_token(i))
              for i in range(NATIVE)]
    if tok.get_vocab_size() != NATIVE or tok.token_to_id("<|pad|>") != PAD:
        raise ValueError("Ufak Zeka sözlüğü değişti")
    return tok, pieces


def align(prefix, ids, native_bytes, morph, codec):
    raw = prefix.encode()
    if b"".join(native_bytes[i] for i in ids) != raw or codec.decode_bytes(morph) != raw:
        raise ValueError("İki parçalama aynı ham başlangıca çözülemedi")
    pos, spans, silent = 0, [], []
    previous_kind = None
    for idx in morph:
        end = pos + len(codec.surfaces[idx])
        kind = codec.entries[idx]["kind"]
        if kind in ("ROOT", "AFFIX"):
            if pos < end:
                spans.append((pos,end,idx))
            elif kind == "AFFIX" and previous_kind in ("ROOT","AFFIX"):
                silent.append((pos-1,idx))
            else:
                raise ValueError("Yüzeysiz P185 ID için sözcük bağı bulunamadı")
        if pos < end:
            previous_kind = kind
        pos = end
    links, zeros, start = [], [], 0
    for token in ids:
        end = start + len(native_bytes[token])
        links.append([[idx, min(end,b)-max(start,a)] for a,b,idx in spans if a < end and start < b])
        zeros.append([idx for anchor,idx in silent if start <= anchor < end])
        start = end
    if (sum(n for slot in links for _,n in slot) != sum(b-a for a,b,_ in spans)
            or sum(map(len,zeros)) != len(silent)):
        raise ValueError("Kök/ek bayt hizasında kayıp")
    return links, zeros


def pack(row, tok, pieces, codec):
    # Generation starts from an already tokenized prefix. Freeze that boundary
    # for both arms, including a trailing space when present.
    prefix, target = row["prefix"], row["target"]
    p = tok.encode(prefix, add_special_tokens=False).ids
    y = tok.encode(target, add_special_tokens=False).ids
    if not p or not y or b"".join(pieces[i] for i in y) != target.encode():
        raise ValueError("Ufak Zeka hedef hizası farklı " + row["id"])
    links, zeros = align(prefix,p,pieces,row["P185"],codec)
    if len(p)+len(y) > 96:
        raise ValueError("Kayıpsız ortak uzunluk aşıldı")
    return dict(id=row["id"], doc=row["doc"], split=row["split"], p=p, y=y, links=links, zeros=zeros,
                sizes=[len(pieces[i]) for i in p], nbytes=len(target.encode()),
                boundary_diff=p+y != tok.encode(prefix+target,add_special_tokens=False).ids)


def prepare():
    from codec_p21 import Tokenizer as Codec
    tok, pieces = native_tools()
    codec = Codec()
    rows = [pack(row,tok,pieces,codec) for row in source_rows()]
    known = {idx for r in rows if r["split"] == "train" for slot in r["links"] for idx,_ in slot}
    known.update(idx for r in rows if r["split"] == "train" for slot in r["zeros"] for idx in slot)
    audit = {}
    for role in ("train","dev","news"):
        group = [r for r in rows if r["split"] == role]
        stat = Counter(samples=len(group), docs=len({r["doc"] for r in group}),
                       target_bytes=sum(r["nbytes"] for r in group), target_tokens=sum(len(r["y"]) for r in group),
                       boundary_differences=sum(r["boundary_diff"] for r in group))
        for r in group:
            for j,slot in enumerate(r["links"]):
                keep = []
                for idx,n in slot:
                    if idx in known:
                        keep.append([idx,n])
                        stat[codec.entries[idx]["kind"]+"_bytes"] += n
                    else:
                        stat["unseen_bytes"] += n
                r["links"][j] = keep
                zero = r["zeros"][j]
                r["zeros"][j] = [idx for idx in zero if idx in known]
                stat["zero_affixes"] += len(r["zeros"][j])
                stat["unseen_zero_affixes"] += len(zero) - len(r["zeros"][j])
            stat["samples_with_morph"] += any(r["links"]) or any(r["zeros"])
        audit[role] = dict(stat)
    if [(audit[k]["samples"],audit[k]["target_bytes"]) for k in ("train","dev","news")] != [
            (3072,40417),(512,6842),(512,7868)]:
        raise ValueError("P198/P200 örnek veya bayt sayıları farklı")
    tmp = CACHE.with_suffix(".part")
    with tmp.open("wb") as stream, gzip.GzipFile(filename="", fileobj=stream, mode="wb", mtime=0) as out:
        for row in rows:
            out.write((json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n").encode())
    tmp.replace(CACHE)
    material = dict(counts=audit, cache=digest(CACHE), train_physical_ids=sorted(known),
                    parents={str(p.relative_to(ROOT).as_posix()):digest(p) for p in
                             (P198/"pairs.jsonl.gz",P200/"encoded-news.json",MODEL/"tokenizer.json")})
    (BASE/"material.json").write_text(json.dumps(material,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(audit)


if __name__ == "__main__":
    prepare()
