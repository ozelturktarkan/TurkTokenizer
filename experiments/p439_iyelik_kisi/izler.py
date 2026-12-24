"""İlk geçiş. Ham yazımlar, P21 adayları ve kayıtlı bağ durumları. Beklenti almaz."""
import json
from itertools import groupby
from context_p21 import prepare_text, MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p418_tamlayan_tamlanan.bag import Word
from experiments.p421_yanlis_askiya_alma.zincir import trace
from experiments.p424_train_kapsam.tarama import load_cache
from .hazirla import HERE, ROOT, digest, lines, outside_controls, read, require, run
from .kisi import compare, compatible, LIVE


def dump(r):
    return json.dumps(r, ensure_ascii=False, separators=(",",":"))+"\n"


def design_records(cache, rules, lock, tick):
    # P421'deki A–D için mevcut izi koru. Kararlı P21'i yalnız yeni, eksik yazımlara çağır.
    old = list(lines(run(421)/"baglar.jsonl"))
    for row in old:
        yield row
    plans = {k:prepare_text(v) for k,v in read(HERE/"metinler.json").items()}
    needed = {p.text[u.start:u.end] for p in plans.values() for u in p.units if u.kind in MORPH_KINDS}
    lookup = {raw:dict(raw=raw, origin=cache[raw]["source"], search_complete=cache[raw]["search_complete"],
                       candidate_keys=list(cache[raw]["candidate_keys"])) for raw in needed if raw in cache}
    for r in old:
        for u in r["units"]:
            if u["raw"] in needed and u["raw"] not in lookup:
                lookup[u["raw"]] = {k:u[k] for k in ("raw","origin","search_complete","candidate_keys")}
    missing = sorted(needed - lookup.keys())
    if missing:
        from typed_candidates_p21 import Analyzer
        tick(f"Yeni tasarımlarda {len(missing)} eksik yazım için donmuş P21")
        engine = Analyzer()
        require(engine.manifest() == lock["native_manifest"], "P21 sağlayıcısı")
        for w in missing:
            entry = engine.candidates(w)
            require(entry["raw"] == w and type(entry["search_complete"]) is bool, w)
            lookup[w] = dict(raw=w, origin="P439_NATIVE", search_complete=entry["search_complete"],
                             candidate_keys=sorted({p["key"] for p in entry["paths"]}))
    for k,plan in plans.items():
        # trace içindeki P421- öneki yalnız yerel adres biçimidir. G kimlikleri yeni metinlerdir.
        yield trace(k, plan, lookup, rules)


def designed(row, rules):
    units = row["units"]
    pos = {u["position"]:i for i,u in enumerate(units)}
    words = [Word(u["position"], u["raw"], tuple(u["candidate_keys"]), u["search_complete"]) for u in units]
    edges = []
    for e in row["edges"]:
        i,j = pos[e["owner"]],pos[e["head"]]
        rf = e["p419"]["modes"]["RF"]["state"]
        state = e["p420"]["modes"]["TK"]["state"] if e["p420"] else rf
        pairs = e["p419"]["joint_nonfinite_free"] or e["p418"]["support_pairs"]
        trial = compare(words[i],words[j],pairs,rf,rules,e["p416_if_link"])
        edges.append(dict(i=i, j=j, gate=state, rf=rf, scope=e["p418"]["scope"],
                          original=e["p418"]["support_pairs"], trial=trial))
    return dict(case=row["case"], text=row["text"], aligned=row["aligned"], units=units,
                gaps=row["gaps"], edges=edges, applied=False)


def raw_stream(path):
    # Filtreye yalnız konum, içerik kimliği ve yazım geçer. Hiçbir etiket veya öneri taşınmaz.
    for r in lines(path):
        sid,index = r["address"].rsplit("/",1)
        yield sid,int(index),r["signature"],r["raw"]


def endpoint(sid, i, words, cache):
    raw = words[i]
    c = cache[raw]
    require(c["search_complete"] and c["candidate_keys"], (sid,i))
    return Word(f"{sid}/{i}",raw,c["candidate_keys"],True)


def training(cache, rules, tick):
    raw = groupby(raw_stream(run(435)/"konumlar.jsonl.gz"), key=lambda x:x[0])
    for n,(r,(sid,records)) in enumerate(zip(lines(run(424)/"tarama.jsonl"),raw,strict=True),1):
        require(sid == r["sid"], sid)
        words = []
        for _,i,signature,w in records:
            require(signature == r["signature"] and i == len(words), sid)
            words.append(w)
        require(len(words) == r["tokens"], sid)
        for e in r["edges"]:
            i,j = e["i"],e["j"]
            a,b = endpoint(sid,i,words,cache),endpoint(sid,j,words,cache)
            require(outside_controls(a.position,b.position,rules.controls),
                    ("Ayrı kontrol adresi",a.position,b.position))
            state = e["ek"]
            # RF, açık durumdaki 'clause' engelini ancak iki uç da fiilimsisizse kaldırabilir.
            pairs = compatible(a,b,nonfinite_free="clause" in e["scope"]) if state in LIVE else []
            require(state not in LIVE or (pairs and e["rf"] in LIVE), (sid,i,j))
            trial = compare(a,b,pairs,state,rules)
            yield dict(addresses=[a.position,b.position], raw=[a.raw,b.raw], signature=signature,
                       slot=e["slot"], rf=e["rf"], tk=e["tk"], trial=trial)
        if n%5000 == 0:
            tick(f"TRAIN · {n} cümle")


def scan(out, lock, tick):
    rules = Rules()
    require(len(rules.controls)==55, "Yazım ve aday eksikliği")
    prep = read(HERE/"preparation.json")
    cache,_ = load_cache(prep["inventory"]["cache"], tick)
    design = out/"tasarim.jsonl"
    if "resume" in prep:
        saved = prep["resume"]
        source = ROOT/saved["file"]
        require(source.resolve() != design.resolve() and digest(source) == saved["sha256"],
                "Önceki tasarım kaydı değişti")
        design.write_bytes(source.read_bytes())
        require(digest(design) == saved["sha256"], "Tasarım kopyası")
        tick(f"İlk koşudan {saved['sentences']} tasarım kaydı doğrulandı")
    else:
        tick("P421 kayıtları ve yeni kişi denetimleri")
        with design.open("w",encoding="utf8",newline="\n") as dest:
            for row in design_records(cache, rules, lock, tick):
                dest.write(dump(designed(row,rules)))
    tick("Kayıtlı P424 bağlantıları ve P435 yazımları")
    with (out/"train.jsonl").open("w",encoding="utf8",newline="\n") as dest:
        for row in training(cache, rules, tick):
            dest.write(dump(row))
