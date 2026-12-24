"""Bir sözcüğün farklı görevleri arasında yalnız aynı P21 anahtarını paylaş."""
PAIRS = {
    frozenset(("K12.1","K10.2")): "zaman ve birleşik eylem",
    frozenset(("K16.3","K17.2")): "içerik ve edilgenlik",
}


def combine(rows):
    if not rows:
        raise ValueError("Birim yok")
    u = rows[0]
    kept = set(u["keys"])
    active = []
    for v in rows:
        if (u["position"],u["raw"],u["context"]) != (v["position"],v["raw"],v["context"]):
            raise ValueError("Metin veya konum farklı")
        if set(v["keys"]) != kept or not set(v["paths"]) <= kept:
            raise ValueError("Adaylar farklı")
        if v["branch"]:
            active.append(v)
        elif v["paths"]:
            raise ValueError("Görevsiz destek")
    result = dict(position=u["position"],raw=u["raw"],packages=[v["package"] for v in active],
                  branches=[v["branch"] for v in active],family=None,common=[],changed=False,applied=False)
    if len(active)<2:
        return dict(result,state="tek görev" if active else "öneri yok")
    family = PAIRS.get(frozenset(result["branches"]))
    if len(active)!=2 or not family or len(set(result["packages"]))!=2:
        return dict(result,state="ayrı tut")
    result["family"] = family
    if any(not v["complete"] or not v["paths"] for v in active):
        return dict(result,state="kanıt eksik")
    left,right = [set(v["paths"]) for v in active]
    common = left & right
    if not common:
        return dict(result,state="çelişki")
    return dict(result,state="tek yol" if len(common)==1 else "çoklu yol",
                common=sorted(common),changed=(left!=common or right!=common))


def projection(row,decision):
    # Karşılaştırma amaçlı alt küme. Eski dallara veya P21'e yazılmaz.
    if row["package"] in decision["packages"] and decision["common"]:
        return decision["common"]
    return row["paths"]
