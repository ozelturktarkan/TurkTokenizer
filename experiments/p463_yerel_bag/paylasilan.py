"""K18.2 · Yalnız birimler, fiziksel adaylar ve korunan sınırlar."""
from experiments.p461_paylasilan_bas.bag import (
    ACC, FLAGS, THIRD, choices, finite, good, is_conj, lower, noun,
    sentence as base_sentence, subordinate, unpack,
)
from .hazirla import require

MODES = ("p461", "ettirgen", "ilgec", "ortak")
CAUS = "ettirgen"
ADP = "ilgec"


def possessive(u, case=None):
    """Aynı yolda ad + [çoğul] + üçüncü kişi + varsa beklenen dış hâl."""
    keys = []
    for key, _, kind, tags, end in choices(u):
        if kind != "NOUN" or end != "NOUN":
            continue
        if tags[:1] == ("NUMBER_PL",):
            tags = tags[1:]
        if tags and tags[0] in THIRD and tags[1:] == ((case,) if case else ()):
            keys.append(key)
    return keys


def causative(u):
    keys = []
    for key in finite(u):
        _, kind, tags, _ = unpack(key)
        if kind != "VERB" or tags[:1] != ("VOICE_CAUS",):
            continue
        # Tek ettirgenlik, ardından isteğe bağlı yeterlik/olumsuzluk ve çekim.
        tail = tags[1:]
        if tail[:1] == ("ABILITY",):
            tail = tail[1:]
        if tail[:1] == ("POLARITY_NEG",):
            tail = tail[1:]
        if len(tail) == 2 and tail[0].startswith("TAM_") and tail[1].startswith("AGR_"):
            keys.append(key)
    return keys


def third_singular_acc(u):
    return [k for k in possessive(u, ACC) if unpack(k)[2][-2] == "POSS_3_SING"]


def comma_list(at, comma, a, b):
    # Virgül yalnız bu alt ölçümde geçilebilir. İkili ilişki buna bağlı değil.
    owner, first = at(-4), at(-3)
    if not (owner and first and comma and comma["raw"] == "," and not comma["word"]):
        return None
    gen = [k for k, _, kind, tags, end in choices(owner)
           if kind in ("NOUN", "PROPN") and end in ("NOUN", "PROPN")
           and tags in (("CASE_GEN",), ("NUMBER_PL", "CASE_GEN"))]
    members = [first, a, b]
    if not gen or finite(first) or subordinate(first) or is_conj(first):
        return None
    paths = {v["address"]: third_singular_acc(v) for v in members}
    if not all(paths.values()):
        return None
    return dict(owner=owner["address"], owner_keys=gen, comma=comma["address"],
                members=paths, applied=False)


def postposition_context(at):
    # [yalın ad + iyelikli ad] X ve Y için [ad + nesne + mastar].
    base, compound, modifier, obj, inf = (at(j) for j in (-3, -2, 3, 4, 5))
    if not all((base, compound, modifier, obj, inf)):
        return None
    if any(is_conj(v) or finite(v) or subordinate(v) for v in (base, compound, modifier, obj, inf)):
        return None
    def plain(u):
        return [k for k, _, kind, tags, end in choices(u)
                if kind == end == "NOUN" and not tags]
    # Türemiş adları da kabul et. Ayrı bir belirtme öbeği ve mastar aranır.
    obj_keys = [k for k, _, _, tags, end in choices(obj)
                if end == "NOUN" and len(tags) >= 2 and tags[-2] in THIRD and tags[-1] == ACC]
    inf_keys = [k for k, _, kind, tags, end in choices(inf)
                if kind == "VERB" and end == "NOUN" and tags == ("INF_MAK",)]
    parts = [plain(base), possessive(compound), plain(modifier), obj_keys, inf_keys]
    if not all(parts):
        return None
    return dict(compound=[base["address"], compound["address"]],
                object_control=[modifier["address"], obj["address"], inf["address"]],
                paths={u["address"]: keys for u, keys in zip((base, compound, modifier, obj, inf), parts)})


def existing(q):
    if not q["branch"]:
        return None
    return dict(position=q["position"], left=q["left"], right=q["right"], head=q["action"]["position"],
                role=q["role"], case=q["case"], left_keys=q["left_keys"], right_keys=q["right_keys"],
                head_keys=q["action"]["keys"], mechanism="p461", branch=q["branch"], signals=q["signals"],
                detail=dict(prefix=q["prefix"], gap=q["action"]["gap"], echo=q["echo"]), applied=False)


def extend(units, i, blocked, rules):
    join = units[i]
    def unit(offset):
        j = i + offset
        if 0 <= j < len(units):
            v = units[j]
            if v["group"] == join["group"] and v["address"] not in blocked:
                return v
        return None
    def at(offset):
        v = unit(offset)
        return v if v and good(v, blocked) else None
    result = dict(ettirgen=None, ilgec=None, reason="sinir", imperative_keys=[], adp_keys=[])
    a, b, h = at(-1), at(1), at(2)
    if not (at(0) and is_conj(join) and a and b and h):
        return result
    if any(is_conj(v) or finite(v) or subordinate(v) for v in (a, b)) or is_conj(h):
        result["reason"] = "ayri_oge"
        return result
    def link(mode, left, right, heads, role, case, detail):
        gate = rules.review(join["address"], join["keys"], FLAGS, source="P463 · " + mode)
        require(not gate["applied"] and gate["reasons"] == ["relation_only"]
                and [r["code"] for r in gate["branches"]] == ["K18.2"]
                and gate["branches"][0]["relation_only"] and not gate["branches"][0]["compatible"],
                "K18.2 ilişki sözleşmesi")
        return dict(position=join["address"], left=a["address"], right=b["address"], head=h["address"],
                    role=role, case=case, left_keys=left, right_keys=right, head_keys=heads,
                    mechanism=mode, branch="K18.2", signals=list(FLAGS), detail=detail, applied=False)

    verbs = causative(h)
    post = [k for k, root, kind, tags, end in choices(h)
            if kind == end == "ADP" and lower(root) == "için" and not tags]
    result["adp_keys"] = post
    result["imperative_keys"] = [k for k in finite(h) if "TAM_IMP" in unpack(k)[2]]
    result["reason"] = "bas_uyumsuz"
    if verbs:
        left, right = noun(a, ACC), noun(b, ACC)
        result["reason"] = "belirtme_eksik"
        if left and right:
            detail = dict(list_scope=comma_list(at, unit(-2), a, b))
            result[CAUS] = link(CAUS, left, right, verbs, "belirtili_nesne", ACC, detail)
    if post:
        left, right = possessive(a), possessive(b)
        result["reason"] = "iyelik_eksik"
        if left and right:
            context = postposition_context(at)
            result["reason"] = "ilgec_baglami_eksik"
            if context:
                result[ADP] = link(ADP, left, right, post, "ortak_ilgeç", None, context)
    options = [m for m in (CAUS, ADP) if result[m]]
    if options:
        result["reason"] = options[0] if len(options) == 1 else "iki_bas_turu"
    return result


def select(base, extension, mode):
    # Eski kabulün önceliği korunur. Rakip öneriler izde görünür.
    if base["branch"]:
        return existing(base)
    if mode == "p461":
        return None
    if mode in (CAUS, ADP):
        return extension[mode]
    require(mode == "ortak", mode)
    if extension[CAUS] and extension[ADP]:
        return None
    return extension[CAUS] or extension[ADP]


def sentence(units, blocked, rules):
    base = base_sentence(units, blocked, rules)
    result = {}
    for i, u in enumerate(units):
        q = base.get(u["address"])
        if q:
            ext = extend(units, i, blocked, rules)
            result[u["address"]] = dict(relation=q, extension=ext, shared=select(q, ext, "ortak"))
    return result
