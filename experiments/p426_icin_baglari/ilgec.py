"""Yalnız kanonik adaylar ve aynı P21 grubundaki komşuluk üzerinden gözlem."""
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p420_tamlayan_turu_kisi.uyum import parse

FAMILIES = ("INF_MAK", "VN_MA", "PART_DIK", "PART_FUT")
MODES = ("EK", "MAK", "ANY", "COMMON", "ALL")
PERSON = {f"POSS_{i}_{n}" for i in (1, 2, 3) for n in ("SING", "PLUR")}


def family(key):
    """Aynı anahtarda en dıştaki biçimi denetle. İçteki olay tek başına yetmez."""
    _, _, events, final = _parse(key)
    if final == "NOUN" and events[-1:] == ("INF_MAK",):
        return "INF_MAK"
    if final not in {"NOUN","ADJ"} or not events or events[-1] not in PERSON:
        return None
    stem = events[:-1]
    if stem[-1:] == ("NUMBER_PL",):
        stem = stem[:-1]
    if stem[-1:] == ("ZERO_NOUN",):
        stem = stem[:-1]
    if stem and stem[-1] in FAMILIES[1:]:
        return stem[-1]
    return None


def readings(keys):
    roles = dict(adposition=[], genitive=[], possessive=[], imperative=[])
    for k in keys:
        p = parse(k)
        if p.plain("ADP"):
            roles["adposition"].append(k)
        if p.owners:
            roles["genitive"].append(k)
        if p.final == "NOUN" and p.events[-1:] == ("POSS_2_SING",):
            roles["possessive"].append(k)
        if p.final == "VERB" and p.events[-2:] == ("TAM_IMP","AGR_2_PLUR"):
            roles["imperative"].append(k)
    return roles


def inspect(left, target, boundary=None):
    roles = readings(target)
    candidates = sorted(set(left)) if not boundary else []
    hits, rejected = {}, []
    for k in candidates:
        f = family(k)
        if f:
            hits.setdefault(f, []).append(k)
        else:
            rejected.append(k)
    # COMMON bir ara ölçüm. İçte kalan olay ancak başka bir tam yol varsa destek sayılır.
    common = [f for f in hits if all(f in _parse(k)[2] for k in candidates)]
    unanimous = bool(hits and not rejected and len(hits) == 1)
    if boundary or not candidates:
        reason = boundary or "missing"
    elif not roles["adposition"]:
        reason = "no_adp"
    elif not hits:
        reason = "no_form"
    elif unanimous:
        reason = "all"
    elif common:
        reason = "common"
    else:
        reason = "alternative"
    return dict(roles=roles, witnesses=hits, competing=rejected, common=common,
                unanimous=unanimous, reason=reason, boundary=boundary,
                left_count=len(candidates), selected=False)


def compare(info, previous, pairs):
    # Önceki EK varsayımı ancak kayıtlı ilgi yolunun ilgeç rakibi varsa askıya alınabilir.
    linked = any(g in info["roles"]["genitive"] for g, _ in pairs)
    active = bool(linked and info["roles"]["adposition"])
    triggers = dict(EK=False, MAK="INF_MAK" in info["witnesses"], ANY=bool(info["witnesses"]),
                    COMMON=bool(info["common"]), ALL=info["unanimous"])
    return {name: "defer" if active and previous == "hypothesis" and flag else previous
            for name, flag in triggers.items()}


def context(plan, mapping, tokens, pos, cache, reserved, sid):
    """Ham konum ve birim grubu korunur. Eksik komşu üzerinden atlama yapılmaz."""
    reverse = {i:j for j,i in mapping.items()}

    def get(i):
        if i not in reverse or f"{sid}/{i}" in reserved:
            return None, []
        u = plan.units[reverse[i]]
        raw = tokens[i]
        record = cache.get(raw, {})
        if (u.group is None or plan.text[u.start:u.end] != raw
                or record.get("search_complete") is not True):
            return None, []
        return u, record.get("candidate_keys", [])

    target, keys = get(pos)
    if target is None or not keys:
        return inspect([], [], "target_missing")
    if pos == 0:
        return inspect([], keys, "start")
    before, left = get(pos-1)
    if before is None or not left:
        return inspect([], keys, "left_missing")
    if before.group != target.group or plan.text[before.end:target.start].strip(" \t"):
        return inspect([], keys, "boundary")
    return inspect(left, keys)
