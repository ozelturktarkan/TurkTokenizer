"""P425 · Bir P418 kesitini çevreleyen eşgüdüm sınırlarının okuma tanıkları."""
from experiments.p418_tamlayan_tamlanan.bag import _reason, reading
from experiments.p420_tamlayan_turu_kisi.uyum import parse, paths, lower

POSITIVE = {"parallel", "external"}


def margins(stream, index, controls):
    """P418'in sınırlarını aynı akışta bul. None üzerinden komşu arama."""
    markers, sides, part, before = {}, {}, [], None
    for w in [*stream, None]:
        if w is None:
            reason = "boundary"
        else:
            ks = w.keys if w.complete and w.position and w.position not in controls else ()
            reason = _reason(w, tuple(reading(k) for k in ks), controls)
        if not reason:
            part.append(index[w.position])
            continue
        after = None
        if reason == "coordination":
            after = index[w.position]
            markers[after] = w
        for i in part:
            sides[i] = [k for k in (before, after) if k is not None]
        before, part = after, []
    return markers, sides


def case(p):
    if p.events and p.events[-1].startswith("CASE_"):
        return p.events[-1]
    return "unmarked"


def outer_class(p):
    # İyelik, ilgi veya fiilimsi alternatifi varsa dışarıda sayma.
    if p.owners or p.poss or p.embedded:
        return None
    if p.final in {"ADJ", "ADV", "NUM"} and not p.events:
        return p.final
    if p.final in {"NOUN", "PROPN"} and case(p) in {"CASE_DAT", "CASE_LOC", "CASE_ABL", "CASE_ACC"}:
        return case(p)
    return None


def flank(word):
    options = paths(word)
    kinds = {outer_class(p) for p in options}
    return next(iter(kinds)) if len(kinds) == 1 else None


def examine(join, marker, edge, pool, words):
    """Adaylar yalnız komşu kesitlerin bağlaca bitişik uçlarından gelir."""
    i, j = edge["i"], edge["j"]
    left = join < i
    distance = (i-join if left else join-j)-1
    other = join-1 if left else join+1
    opts = paths(marker)
    n = sum(p.final == "CONJ" for p in opts)
    certainty = "only" if n and n == len(opts) else "mixed" if n else "surface"
    evidence = {}
    peers = []
    if distance == 0 and other in words:
        # İki ayrı tamlama. Her kol için bir yerel aday çifti ve aynı dış hâl.
        for partner in pool:
            if (partner["j"] if left else partner["i"]) != other:
                continue
            witness = next(([a, b, c, d] for a, b in edge["pairs"] for c, d in partner["pairs"]
                            if case(parse(b)) == case(parse(d))), None)
            if witness:
                peers.append(dict(pair=[partner["i"], partner["j"]], keys=witness))
        if peers:
            evidence["parallel"] = peers
        # Paylaşım olasılığı. Aynı baş anahtarına iki ilgi ya da aynı ilgiye iki baş.
        for g, h in edge["pairs"]:
            for p in paths(words[other]):
                if left and parse(h).poss in p.owners:
                    evidence.setdefault("shared_head", [p.key, g, h])
                if not left and p.poss in parse(g).owners and case(p) == case(parse(h)):
                    evidence.setdefault("shared_owner", [g, h, p.key])
    elif distance > 0:
        # Salt uzaklık yetersiz. Bağlacın iki komşusu da aynı bağımsız görevi göstermeli.
        a, b = words.get(join-1), words.get(join+1)
        kind = flank(a)
        if kind and kind == flank(b):
            evidence["external"] = dict(kind=kind, keys=[list(a.keys), list(b.keys)])
    category = "unknown" if not evidence else next(iter(evidence)) if len(evidence) == 1 else "conflict"
    return dict(index=join, raw=marker.raw, form=lower(marker.raw), keys=list(marker.keys),
                side="left" if left else "right", distance=distance, certainty=certainty,
                category=category, evidence=evidence)


def classify(edge, pool, markers, sides, words):
    joins = sides[edge["i"]]
    if joins != sides[edge["j"]] or not joins:
        raise ValueError("Eşgüdüm sınırı bulunamadı")
    context = [examine(k, markers[k], edge, pool,
                       {x: words[x] for x in (k-1, k+1) if x in words and k in sides.get(x, ())})
               for k in joins]
    kinds = {c["category"] for c in context}
    kind = next(iter(kinds)) if len(kinds) == 1 else "conflict"
    return dict(category=kind, direction="both" if len(context) > 1 else context[0]["side"],
                margins=context)


def exclusions(edge, pool):
    """Her neden korunur. Paralel kollardan biri elenirse öteki tek başına açılmaz."""
    reasons = []
    if edge["category"] not in POSITIVE:
        reasons.append("structure")
    if len(edge["margins"]) != 1:
        reasons.append("two_sides")
    if any(c["certainty"] != "only" for c in edge["margins"]):
        reasons.append("marker")
    if edge["trial"]["tk"] != "hypothesis" or edge["trial"]["ek"] != "hypothesis":
        reasons.append("later_check")
    if edge["rivals"]:
        reasons.append("rival")
    if edge["category"] == "parallel":
        peers = [p["pair"] for c in edge["margins"] for p in c["evidence"].get("parallel", [])]
        if len(peers) != 1:
            reasons.append("partner")
        else:
            peer = pool[tuple(peers[0])]
            reciprocal = [p["pair"] for c in peer["margins"] for p in c["evidence"].get("parallel", [])]
            if (peer["rivals"] or peer["category"] != "parallel" or len(peer["margins"]) != 1
                    or reciprocal != [[edge["i"], edge["j"]]]
                    or peer["trial"]["tk"] != "hypothesis" or peer["trial"]["ek"] != "hypothesis"):
                reasons.append("partner")
    return reasons
