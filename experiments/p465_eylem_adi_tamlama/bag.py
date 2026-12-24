"""K08.2 solda, K03.3 başta. Metin, fiziksel yollar ve etiketsiz P464 izleri."""
import json
from experiments.p451_eylem_adi_emir.bag import FLAGS as ACTION_FLAGS, forms, warning
from experiments.p458_belirtisiz_tamlama.bag import FLAGS as NOUN_FLAGS, THIRD, describe, unpack
from experiments.p464_eylem_adi_yerel_bag.bag import simple, span
from .hazirla import require

MODES = ("p464", "yalin", "ek_fiil", "ortak")


def dual(u):
    f = forms(u)
    bans = [k for k in f.get("ban", []) if unpack(k)[2][-1] == "AGR_2_SING"]
    return bool(f.get("name") and bans)


def compatible(rules, unit, keys, code):
    flags = ACTION_FLAGS[code] if code == "K08.2" else NOUN_FLAGS
    gate = rules.review(unit["address"], unit["keys"], flags, source="P465 · koşullu bağ")
    require(not gate["applied"] and [b["code"] for b in gate["branches"]] == [code], code)
    return sorted(set(keys).intersection(gate["compatible"]))


def old_state(x, q):
    role = q["role"]
    link = q["links"][0] if role != "defer" and len(q["links"]) == 1 else None
    ref = link["anchor"] if link else None
    addr = None
    if ref and ref["code"] == x["code"]:
        addr = x["units"][ref["index"]]["address"]
    elif ref:
        addr = ref["code"] + "/" + str(ref["index"])
    return dict(role=role, anchor=addr, heads=ref["keys"] if ref else [], supported=q["supported"],
                reason=link["reason"] if link else "ertele", alternatives=[], peer=None,
                scope_open=False, risks=[], applied=False)


def nominal_base(kind, tags):
    # Üçüncü kişi iyeliğinden önce gerçekten ad olan tabanlar.
    return ((kind == "NOUN" and not tags) or
            (kind == "VERB" and tags in (("PART_AN",), ("PART_AN", "ZERO_NOUN"))))


def extended(key, mode):
    _, kind, tags, end = unpack(key)
    if mode == "ek_fiil" and end == "VERB" and tags[-2:] == ("COP_GENERAL", "AGR_3_SING"):
        body = tags[:-2]
    elif mode == "ki" and end == "ADJ" and tags[-2:] == ("CASE_LOC", "REL_KI_ADJ"):
        body = tags[:-2]
    else:
        return False
    if not body or body[-1] not in THIRD:
        return False
    base = body[:-1]
    if base[-1:] == ("NUMBER_PL",):
        base = base[:-1]
    if not nominal_base(kind, base):
        return False
    # PART_AN ile biten kısa yolda doğrudan adlaşma fiziksel anahtarda olmalı.
    if base == ("PART_AN",):
        return json.loads(key)[2][0][1] == "NOUN"
    return True


def mixed(x, i):
    # Eylem adı + bağlaç + yalın ad + iyelikli ad-DA-ki + nitelenen ad.
    if not span(x, i, i+4):
        return None
    units = x["units"]
    if units[i+1]["raw"].lower() not in ("ve", "veya", "yahut") or not simple(x, i+1, "CONJ"):
        return None
    noun = simple(x, i+2, "NOUN")
    peer_forms = forms(units[i+2])
    if not noun or any(peer_forms.get(f) for f in ("gen", "name", "ban")):
        return None
    outer = [k for k in units[i+4]["keys"] if unpack(k)[1] == unpack(k)[3] == "NOUN"
             and not any(t.startswith(("TAM_", "COP_")) for t in unpack(k)[2])]
    heads = [k for k in units[i+3]["keys"] if extended(k, "ki")]
    if not heads or not outer:
        return None
    return dict(position=units[i+2]["address"], keys=noun, conjunction=units[i+1]["address"],
                outer=units[i+4]["address"], outer_keys=outer), heads


def inspect(x, i, q, rules):
    """Aynı fiziksel anahtarda görülen özellikleri kullan. Yolları uçlarıyla sakla."""
    base = old_state(x, q)
    variants = {m:base for m in MODES}
    if (not span(x, i, i) or not dual(x["units"][i]) or warning(x, i)
            or q["role"] not in ("defer", "K08.2")):
        return variants
    units = x["units"]
    left = units[i]
    verbal = compatible(rules, left, forms(left)["name"], "K08.2")
    if not verbal:
        return variants

    def combine(j, head_keys, reason, plain, peer=None):
        head = units[j]
        heads = sorted(set(head_keys))
        if not heads:
            return None
        # K03.3 sınaması sağdaki baş içindir. VN_MA koşulunu başa taşımıyoruz.
        third = compatible(rules, head, heads, "K03.3") if plain or peer else []
        if (plain or peer) and not third:
            return None
        paths = [dict(branch="K08.2", position=left["address"], keys=verbal,
                      anchor=head["address"], heads=heads)]
        if plain or peer:
            paths.append(dict(branch="K03.3", position=peer["position"] if peer else left["address"],
                              keys=peer["keys"] if peer else plain, anchor=head["address"], heads=third))
        risks = []
        if peer:
            risks.append("baş yalnız ikinci ögeye de bağlanabilir")
        if any("CASE_ACC" in unpack(k)[2] and not THIRD.intersection(unpack(k)[2])
               for k in head["keys"]):
            risks.append("iyeliksiz belirtme rakibi")
        if span(x, j, j+1) and any(describe(k) for k in units[j+1]["keys"]) and any(
                describe(k) and describe(k)[1]=="yalin" for k in heads):
            risks.append("sonraki iyelikli ad üst baş olabilir")
        return dict(role="K08.2", anchor=head["address"], heads=heads,
                    supported=sorted(set(verbal + plain)), alternatives=paths,
                    peer=peer, scope_open=bool(peer), risks=risks, reason=reason, applied=False)

    if q["role"] == "K08.2":
        if not span(x, i, i+1) or base["anchor"] != units[i+1]["address"]:
            return variants
        plain = simple(x, i, "NOUN")
        if not plain or forms(left).get("gen") or not set(base["supported"]) <= set(verbal):
            return variants
        heads = [k for k in base["heads"] if describe(k)]
        if not heads:
            return variants
        joint = combine(i+1, heads, "yalın ad veya eylem adı", plain)
        if joint:
            # Eski K08.2 baş yolları da korunur. K03.3 daha dar bir alt küme kullanabilir.
            joint["heads"] = base["heads"]
            joint["alternatives"][0]["heads"] = base["heads"]
            for m in MODES[1:]:
                variants[m] = joint
        return variants

    if q["links"] or not span(x, i, i+1):
        return variants
    cop = [k for k in units[i+1]["keys"] if extended(k, "ek_fiil")]
    pair = mixed(x, i)
    if cop and pair:
        return variants
    if cop:
        joint = combine(i+1, cop, "ek fiilden önce üçüncü kişi iyeliği", simple(x, i, "NOUN"))
        if joint:
            variants["ek_fiil"] = variants["ortak"] = joint
    elif pair:
        peer, heads = pair
        joint = combine(i+3, heads, "karma eşgüdüm ve -ki öncesi iyelik", [], peer)
        if joint:
            variants["ortak"] = joint
    return variants
