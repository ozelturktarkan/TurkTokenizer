"""P416 biçim koşulları ve kayıtlı adayların kesişim denetimi."""
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import parse_key,matches


def fits(key,spec):
    # Boş şart, ilişki bildirir. Sözcük yolunu desteklemez.
    return bool(spec) and matches(parse_key(key),spec)


def inspect(row,specs):
    evidence=[]
    role=row["role"]
    allowed=set()
    given=set(row["keys"])
    for code,paths in row["branches"].items():
        spec=specs[code]
        if bool(spec)==(role=="ilişki"):
            raise ValueError("Bağ ve biçim karıştı")
        paths=set(paths)
        if not spec and paths:
            raise ValueError("İlişki dalı yol seçemez")
        missing=paths-given
        unsupported={k for k in paths&given if not fits(k,spec)}
        valid=paths-missing-unsupported
        allowed.update(valid)
        evidence.append(dict(code=code,offered=len(paths),missing=sorted(missing),
                             mismatch=sorted(unsupported),valid=sorted(valid)))
    if role=="ilişki":
        state="ilişki" if row["links"] and all(row["links"]) else "bağ yok"
    elif any(x["missing"] or x["mismatch"] for x in evidence):
        state="incele"
    elif not allowed:
        state="önerisiz"
    else:
        state="tek" if len(allowed)==1 else "çoklu"
    # Desteksiz bir öneriyi diğer önerilerin lehine kullanma.
    return dict(evidence=evidence,paths=sorted(allowed) if state in ("tek","çoklu") else [],state=state)


def check_link(link,specs):
    kept=[]
    plural=[]
    for a,b in link["pairs"]:
        if fits(a,specs["K03.1"]) and fits(b,specs["K03.2"]):
            kept.append([a,b])
            if fits(a,specs["K05.4"]):
                plural.append([a,b])
    return dict(valid=kept,plural=plural,unmatched=len(link["pairs"])-len(kept))


def merge(rows):
    # Aynı kayıt içinde seçenekler birlikte tutulur. Ayrı kayıtlar arasındaki
    # kesişim yalnız karşılaştırmadır. Erteleme veto anlamına gelmez.
    active=[set(r["paths"]) for r in rows if r["paths"]]
    if len({v["raw"] for v in rows})!=1:
        return "yazım ayrışması",[]
    if any(r["state"]=="incele" for r in rows):
        return "iz uyuşmazlığı",[]
    if not active:
        return "yol yok",[]
    common=sorted(set.intersection(*active))
    if not common:
        return "çelişki",[]
    if len(active)==1:
        return "tek kayıt",common
    if all(z==active[0] for z in active):
        return "aynı",common
    return "daralma",common


def compare(paths,other):
    if not paths or not other:
        return "karşılaştırılamaz"
    a,b=set(paths),set(other)
    if a==b:
        return "aynı"
    return "ortak" if a&b else "ayrık"


def pair_support(pairs,left,right):
    if not pairs or not (left or right):
        return None
    # İki uç aynı çiftte desteklenmeli.
    return any((not left or a in left) and (not right or b in right) for a,b in pairs)
