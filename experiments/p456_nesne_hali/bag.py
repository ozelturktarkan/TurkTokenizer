"""K04 · Eylem, öbek ve dış çekim birbirinden ayrı önerilir. Etiket okunmaz."""
from experiments.p455_iyelik_belirtme.bag import (
    TRANSITIVE, THIRD, lower, unpack, choices, nominal, owner, link, action,
    left_evidence, following, head_after, coordinated)
from .hazirla import require

FLAGS = {"K04.1": ("yerel_gecisli_eylem", "hedef_belirtili_nesne"),
         "K04.2": ("hedef_tamlanan", "dis_hal_yok"),
         "K04.3": ("hedef_tamlanan", "hedef_belirtili_nesne")}
ACC = "CASE_ACC"
SG = "POSS_3_SING"


def shape(key):
    """Yalnız doğrudan ad tabanında sayı, iyelik, hâl sırasını kabul et."""
    if nominal(key, ACC):
        return "iyelik_belirtme" if owner(key) else "belirtme"
    _, kind, tags, end = unpack(key)
    if kind in ("NOUN", "PROPN") and end in ("NOUN", "PROPN"):
        tail = tags[1:] if tags[:1] == ("NUMBER_PL",) else tags
        if len(tail) == 1 and tail[0] in THIRD:
            return "yalin_iyelik"
    return None


def branch(rules, unit, code):
    result = rules.review(unit["address"], unit["keys"], FLAGS[code], source="P456 TRAIN geliştirme")
    require(not result["applied"] and [b["code"] for b in result["branches"]] == [code], code)
    return set(result["branches"][0]["compatible"])


def governor(right):
    if not right:
        return None, [], None, "eylem_yok"
    u = right[0]
    direct = action(u)
    verbal = [k for k, root, kind, tags, end in choices(u)
              if kind == "VERB" and lower(root) in TRANSITIVE and end == "NOUN" and tags == ("VN_MA",)]
    # -mA eylem adını sonraki iyelikli baş destekler. Sınırın ötesine geçilmez.
    if verbal and len(right) > 1:
        head = head_after(right[1:2])
        if head:
            return link(u, verbal), [], head, "eylem_adi"
        if direct and all("TAM_IMP" in unpack(k)[2] for k in direct["keys"]):
            return None, [], None, "emir_belirsiz"
    if direct:
        # Aynı yüzeyde hem yalın V+t kökü hem V + ettirgen varsa ikisini koru.
        # Gövde sonrasındaki olaylar ve son tür bire bir aynı olmalı.
        tails = {(lower(root), tags, end) for root, kind, tags, end in map(unpack, direct["keys"])}
        rivals = [k for k, root, kind, tags, end in choices(u)
                  if kind == "VERB" and tags[:1] == ("VOICE_CAUS",)
                  and (lower(root) + "t", tags[1:], end) in tails]
        return link(u, direct["keys"] + rivals), [], None, "ettirgen_rakip" if rivals else "komsu"
    edge, bridge = coordinated(right)
    return edge, bridge, None, "esgudum" if edge else "eylem_yok"


def preceding(units, i, blocked):
    for j in range(i-1, max(-1, i-4), -1):
        u = units[j]
        if (not u["complete"] or not u["word"] or not u["keys"]
                or u["address"] in blocked or u["group"] != units[i]["group"]):
            break
        yield u


def det(u):
    return lower(u["raw"]) == "bir" and any(end == "DET" for *_, end in choices(u))


def simple_noun(u):
    return [k for k, _, kind, tags, end in choices(u) if kind in ("NOUN","PROPN") and not tags and end == kind]


def extended_genitive(left):
    # Uzak tamlayanda yalnız ilgi + (sıfat veya odak zarfı) + bir + baş.
    if len(left) < 2 or not det(left[0]):
        return None
    for n, u in enumerate(left[1:3], 1):
        if any(nominal(k, ACC) for k in u["keys"]) or action(u):
            return None
        gen = [k for k in u["keys"] if nominal(k, "CASE_GEN")]
        if gen:
            return link(u, gen)
        if n > 1 or not any((end == "ADJ" and not tags) or
                            (end == "ADV" and lower(root) in {"yalnızca", "sadece"} and not tags)
                            for _, root, _, tags, end in choices(u)):
            break
    return None


def compound(left):
    """İçte [ad + iyelikli baş], dışta bir başka iyelikli ad."""
    if len(left) < 2 or not simple_noun(left[1]):
        return None
    inner = [k for k in left[0]["keys"] if shape(k) == "yalin_iyelik"]
    return link(left[0], inner)


def clause_pair(right):
    # [nesne + V-ken] [niteleyici + nesne adayı + çekimli V].
    # İlk eylemi atlayıp nesneyi ikinci yargıya bağlama.
    if len(right) < 4:
        return []
    a, adj, obj, b = right[:4]
    first, second = action(a), action(b)
    if (not first or not second or not any(unpack(k)[2][-1:] == ("CONV_KEN",) for k in first["keys"])
            or not any(unpack(k)[3] == "VERB" for k in second["keys"])
            or not left_evidence(adj)["adj"] or action(adj) or action(obj)
            or not any(shape(k) == "belirtme" for k in obj["keys"])):
        return []
    return [v["address"] for v in right[:4]]


def evaluate(rules, units, i):
    u = units[i]
    keys = u["keys"]
    t = dict(position=u["address"], raw=u["raw"], kept=keys, applied=False,
             action=None, head=None, bridge=[], left=None, left_alt=None, left_span=[],
             relation=None, reason="kapsam_disi", governor=None, role=None, clause=[],
             branches={b: [] for b in FLAGS}, selected=[], form=None)
    if (not u["word"] or not u["complete"] or not keys or u["address"] in rules.controls):
        return t
    paths = {k: shape(k) for k in keys}
    if not any(paths.values()) and not any(nominal(k, "CASE_GEN") for k in keys):
        return t
    right = list(following(units, i, rules.controls))
    if any(nominal(k, "CASE_GEN") for k in keys):
        t["head"] = head_after(right)
        if t["head"] or not any(nominal(k, ACC) for k in keys):
            t["reason"] = "ilgi_bagi" if t["head"] else "ilgi_adayi"
            return t
    edge, bridge, head, cue = governor(right)
    t.update(action=edge, bridge=bridge, head=head, governor=cue)
    if not edge:
        t["head"] = head_after(right)
        t["reason"] = cue if not t["head"] else "ad_obegi"
        return t

    # Öbek bir nesne adayıdır. Dış hâl ve tamlanan sinyalleri henüz verilmedi.
    t["role"] = "nesne_adayi"
    left = list(preceding(units, i, rules.controls))
    ev = left_evidence(left[0]) if left else {}
    gen = ev.get("gen") or extended_genitive(left)
    bare, adj = ev.get("bare"), ev.get("adj")
    nested = compound(left)
    plain = {k for k, value in paths.items() if value == "belirtme"}
    owned = {k for k, value in paths.items() if value == "iyelik_belirtme"}
    free = {k for k, value in paths.items() if value == "yalin_iyelik"}
    indefinite = (len(left) >= 2 and det(left[1]) and bare and not adj
                  and any(unpack(k)[1] == "NOUN" for k in bare["keys"]))
    # K04.2 ve K04.1 birbirinin alternatifi. İki ayrı anahtarın olaylarını birleştirme.
    if indefinite and free and not owned:
        candidates = {k for k in free if unpack(k)[2] == (SG,)}
        if candidates:
            t.update(left=bare, relation="belirtisiz_tamlama", left_span=[v["address"] for v in left[:2][::-1]])
            t["branches"]["K04.2"] = sorted(candidates & branch(rules, u, "K04.2"))
            t["selected"] = t["branches"]["K04.2"]
            t["form"] = "yalin_iyelik" if t["selected"] else None
            t["reason"] = "dis_hal_yok" if t["selected"] else "dal_uyusmazligi"
            return t
    if not (plain or owned) or (free and not owned and (gen or (bare and not adj)) and not head):
        t["reason"] = "tamlanan_belirsiz"
        return t
    allowed = set(THIRD)
    relation = None
    support = None
    if owned and gen:
        relation, support = "ilgi", gen
        if all("NUMBER_PL" not in unpack(k)[2] for k in gen["keys"]):
            allowed = {SG}
    elif owned and nested and not plain:
        relation, support = "ic_tamlama", nested
    elif owned and bare and (not adj or not plain):
        relation, support = "ad", bare
        t["left_alt"] = adj
    elif owned and not plain and all(unpack(k)[2][-2:] == ("POSS_2_PLUR", ACC) for k in keys):
        # Sadece tüm fiziksel yollar aynı kişiyi ve hâli taşıyorsa örtük kişi.
        relation, allowed = "ortuk_kisi", {"POSS_2_PLUR"}
    if relation:
        candidates = {k for k in owned if owner(k) in allowed}
        form = "iyelik_belirtme"
    elif plain and (not owned or (adj and not bare)):
        candidates, form = plain, "belirtme"
        if adj:
            relation, support = "niteleyici", adj
        if free and not head and (not adj or det(left[0])):
            t["clause"] = clause_pair(right)
            if not t["clause"]:
                t["reason"] = "dis_hal_belirsiz"
                return t
            relation = "iki_yargi"
    else:
        t["reason"] = "tamlayan_belirsiz"
        return t
    t.update(relation=relation, left=support)
    if support:
        n = next(j for j, v in enumerate(left, 1) if v["address"] == support["position"])
        if relation == "ic_tamlama":
            n = 2
        t["left_span"] = [v["address"] for v in left[:n][::-1]]
    if not candidates:
        t["reason"] = "kisi_belirsiz"
        return t
    first = candidates & branch(rules, u, "K04.1")
    t["branches"]["K04.1"] = sorted(first)
    if form == "iyelik_belirtme":
        first &= branch(rules, u, "K04.3")
        t["branches"]["K04.3"] = sorted(first)
    t["selected"] = sorted(first)
    t["form"] = form if first else None
    t["reason"] = form if first else "dal_uyusmazligi"
    return t
