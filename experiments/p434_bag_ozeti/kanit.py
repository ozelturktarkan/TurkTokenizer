"""Kayıtlı gözlemleri birleştirir. Yeni aday veya seçici kararı üretmez."""
from collections import Counter
import json
from .hazirla import require

LABELS = {
    "outer_case": "İyelikten sonra ortak dış hâl",
    "quantifier": "Çoğul tamlayan ve adıl uyumu",
    "verb_alt": "Adıl ve daha sağda uyumlu fiilimsi",
    "pronoun_open": "Adıl rakibi açık",
    "local": "Yerel iyelik desteği",
    "later": "Daha sağda iyelik ve ek fiil",
    "owner_alt": "Tamlayana rakip ilgeç veya zarf",
    "modifier_open": "Niteleyici rakibi açık",
    "weak": "Yalnız biçimsel rakip",
    "no_rival": "İncelenen türde rakip yok",
    "outside": "Üçüncü kişi iyeliği kapsamı dışında",
}


def index(rows):
    table = {}
    for r in rows:
        key = tuple(r["addresses"])
        require(len(key)==2 and key not in table, ("Tekil adres",key))
        table[key] = r
    return table


def identity(*rows):
    first = rows[0]
    cols = ("sid","document","addresses","signature","slot","i","j")
    require(all(all(r[k]==first[k] for k in cols) for r in rows[1:]),first["addresses"])
    require(first["addresses"]==[first["sid"]+"/"+str(first[k]) for k in ("i","j")]
            and first["i"]<first["j"] and not any(r["applied"] for r in rows),"Konum veya uygulama")


def branch(role, any_rival, review, verb, mod):
    if role=="unlinked":
        require(review=="outside" and not any_rival, "Uygunluk")
        return "outside"
    if role=="unresolved":
        require(review=="not_flagged","Uyarısız")
        return "weak" if any_rival else "no_rival"
    require(any_rival and role in ("modifier","pronoun"),"Uyarı")
    if review in ("quantifier","outer_case"):
        return review
    require(review=="rival","Karşı kanıt")
    if role=="pronoun":
        return "verb_alt" if verb["LOCAL"] else "pronoun_open"
    hits = [k for k in ("LOCAL","LATER","OWNER_ALT") if mod[k]]
    require(len(hits)<=1,"Birden fazla niteleyici açıklaması")
    return hits[0].lower() if hits else "modifier_open"


def tenses(path):
    return {s[0] for s in json.loads(path)[2] if s[0].startswith("TAM_")}


def anchors(verbs, sites):
    # Yapısal izler yalnız inceleme içindir. Kip veya sözcüğe göre eleme yapılmaz.
    result = []
    for site in sites:
        if not site["kept"]:
            continue
        tags = sorted(set().union(*(tenses(p) for p in site["kept"])))
        near = any(v["flags"]["LOCAL"] and v["distance"]+1==site["index"]-verbs["j"]
                   and any("VN_MA" in {k[0] for k in json.loads(p)[2]} for _,p in v["matches"])
                   for v in verbs["sites"])
        result.append(dict(raw=site["raw"],index=site["index"],tenses=tags,
                           vn_imp=near and "TAM_IMP" in tags, paths=site["kept"]))
    return result


def merge(b,c,d,e,control=False):
    identity(b,c,d,e)
    ev,proof,v,m = b["evidence"],c["proof"],d["evidence"],e["proof"]
    f = ev["flags"]
    i,j,end = b["i"],b["j"],b["end"]
    words = b["words"]
    require(end==d["end"]==e["end"] and j<=end<=j+5 and
            d["context"]==e["context"]==" ".join(words[i:end+1]),"Pencere")
    for k,pos in (("owner",i),("head",j)):
        require(c[k]==d[k]==e[k]==words[pos] and (control or b[k]==words[pos]),"Yüzey")
    require(b["previous"]==c["previous"] and ev["role"]==c["old_role"]==d["old_role"]==e["old_role"]
            and f["ANY"]==c["any_rival"] and f["JOINT"]==c["flagged"]==(f["PRON"] or f["PHRASE"])
            and proof["review"]==d["prior_review"]==e["prior"]
            and proof["eligible"]==bool(ev["possessive"]) and ev["possessive"]==proof["heads"]
            and ev["pronouns"]==v["objects"] and not any(o["selected"] for o in (ev,proof,v,m)), "Aday izi")
    if control:
        sites = [dict(index=s["index"],raw=s["raw"],kept=s["kept"]["BAGLAM"]) for s in b["retained_sites"]]
    else:
        sites = b["sites"]
    require(all(j<s["index"]<=end and s["raw"]==words[s["index"]] for s in sites),"Yüklem konumu")
    finite = anchors(dict(j=j,sites=v["sites"]),sites)
    require([s["index"]-j for s in finite]==ev["verbs"]==d["verbs"]==e["verbs"],"Yüklem izi")
    group = branch(ev["role"],f["ANY"],proof["review"],v["flags"],m["flags"])
    return dict(**{k:e[k] for k in ("addresses","sid","document","signature","slot","i","j","end",
                                    "context","owner","head","terminal")},
                previous=b["previous"], role=ev["role"], group=group, alert=f["JOINT"],
                right=ev, pairs=c["pairs"], counter=proof, verbal=v, nominal=m, finite=finite,
                cohort="P429" if control else "P430", applied=False, label=None)


def stats(batch):
    return dict(n=len(batch),unique=len({(r["signature"],*r["slot"]) for r in batch}),
                contents=len({r["signature"] for r in batch}),documents=len({r["document"] for r in batch}))


def counts(batch):
    return dict(Counter(r["group"] for r in batch))
