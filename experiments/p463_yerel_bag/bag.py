"""K18.1 · Aynı zarfın bağlacın hangi yanındaki başa bağlanabildiğini ölç."""
from .paylasilan import choices, good, is_conj, subordinate, unpack
from .hazirla import require

FLAGS = ("yan_cumle_siniri", "yerel_bas_tek")
WINDOW = 6


def adverbs(unit):
    # Biçimden 'yeniden' arama. Türemiş ayrılma okuması zarf kanıtı değildir.
    return [k for k, _, start, tags, end in choices(unit) if start == end == "ADV" and not tags]


def finite_keys(unit):
    """Kip ve kişi birlikte. Kip sonrası koşul ek fiili ayrı olaydır."""
    out = []
    for key, _, _, tags, end in choices(unit):
        if end != "VERB" or len(tags) < 2 or not tags[-1].startswith("AGR_"):
            continue
        j = -3 if tags[-2] == "COP_COND" else -2
        if len(tags) < -j or not tags[j].startswith("TAM_"):
            continue
        if any(t.startswith(("PART_", "CONV_", "VN_", "INF_", "TAM_", "COP_")) for t in tags[:j]):
            continue
        out.append(key)
    return out


def agreement(key):
    tags = unpack(key)[2]
    return (tags[-3] if tags[-2] == "COP_COND" else tags[-2], tags[-1])


def aligned(left, right):
    common = {agreement(k) for k in left} & {agreement(k) for k in right}
    return [[k for k in keys if agreement(k) in common] for keys in (left, right)]


def participles(head, keys, peers, side):
    # Sol -mış ile karşıdaki -mış-sa aynı konum ilişkisini destekleyebilir.
    # Yalnız aynı kök, başlangıç türü ve çatıdaki karşılığı tut.
    if side != "sol" or not any(unpack(k)[2][-3:-1] == ("TAM_EVID","COP_COND") for k in peers):
        return []
    stems = {(r, kind, tags[:-2]) for r, kind, tags, _ in map(unpack, keys)
             if tags[-2] == "TAM_EVID" and tags[-1] == "AGR_3_SING"}
    return [k for k, r, kind, tags, end in choices(head)
            if end == "ADJ" and tags[-1:] == ("PART_MIS",) and (r,kind,tags[:-1]) in stems]


def inspect(units, i, blocked, rules):
    u = units[i]
    if not good(u, blocked):
        return None
    adv = adverbs(u)
    if not adv:
        return None
    q = dict(position=u["address"], adverb_keys=adv, first=None, boundaries=[], heads=[],
             conjunction=None, side=None, head=None, peer=None, finite_keys=[], peer_keys=[],
             participle_keys=[], signals=[], branch=None, applied=False)
    def stop(reason):
        q["reason"] = reason
        return q
    def boundary(j):
        if j < 0 or j >= len(units):
            return "son"
        v = units[j]
        if v["address"] in blocked or v["group"] != u["group"]:
            return "engel"
        if not v["word"]:
            return "noktalama"
        if not good(v, blocked):
            return "eksik"
        if is_conj(v):
            return "baglac"
        if subordinate(v):
            return "zarf_fiil"
        return None
    if boundary(i) or finite_keys(u):
        return stop("zarf_belirsiz")
    # Karşılaştırma için en çok bir bağlacı geçebilen yalın ilk fiil.
    crossed = False
    for j in range(i+1, min(len(units), i+WINDOW+1)):
        edge = boundary(j)
        if edge == "baglac" and not crossed:
            crossed = True
            continue
        if edge:
            break
        keys = finite_keys(units[j])
        if keys:
            q["first"] = dict(position=units[j]["address"], keys=keys, crossed=crossed)
            break

    ends = []
    for step in (-1, 1):
        for distance in range(1, WINDOW+1):
            j = i + step*distance
            edge = boundary(j)
            if edge:
                ends.append(j)
                q["boundaries"].append(dict(kind=edge, position=units[j]["address"] if 0 <= j < len(units) else None))
                break
        else:
            return stop("acik_sinir")
    if any(b["kind"] in ("eksik","engel") for b in q["boundaries"]):
        return stop("korunan_sinir")
    start, end = ends
    joins = [j for j in ends if boundary(j) == "baglac"]
    if len(joins) != 1:
        return stop("tek_baglac_yok")
    conj = joins[0]
    side = "sağ" if conj < i else "sol"
    q.update(conjunction=units[conj]["address"], side=side)
    opposite = conj-1 if side == "sağ" else conj+1
    if boundary(opposite):
        return stop("karsi_sinir")
    peers = finite_keys(units[opposite])
    if not peers:
        return stop("karsi_eylem_yok")
    q.update(peer=units[opposite]["address"], signals=[FLAGS[0]])
    indices = [j for j in range(start+1,end) if finite_keys(units[j])]
    q["heads"] = [units[j]["address"] for j in indices]
    if len(indices) != 1:
        return stop("yerel_bas_sayisi")
    j = indices[0]
    if j <= i or j != end-1 or j-i > 2:
        return stop("bas_yeri")
    if any(not adverbs(v) for v in units[i+1:j]):
        return stop("araya_oge_girdi")
    keys, peers = aligned(finite_keys(units[j]), peers)
    if not keys:
        return stop("kip_kisi_farki")
    extra = participles(units[j], keys, peers, side)
    gate = rules.review(u["address"], u["keys"], FLAGS, source="P463 · eşgüdümde yerel bağ")
    require(not gate["applied"] and gate["reasons"] == ["relation_only"] and
            [v["code"] for v in gate["branches"]] == ["K18.1"] and
            gate["branches"][0]["relation_only"] and not gate["branches"][0]["compatible"],
            "K18.1 ilişki sözleşmesi")
    q.update(head=units[j]["address"], finite_keys=keys, peer_keys=peers, participle_keys=extra,
             signals=list(FLAGS), branch="K18.1")
    return stop("yerel_bag")
