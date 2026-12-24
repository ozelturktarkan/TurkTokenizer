"""Conditional evidence for a single existing ACC path. No model or source labels."""
from experiments.p169_poss_acc_evidence.rules import pairs, parse

VEHICLES = {"kamyon", "kamyonet", "otobüs", "otomobil", "minibüs"}
INF = ["sür", "VERB", [["VN_MA", "NOUN"], ["CASE_DAT", "-"]], "NOUN"]
TRY = ["çalış", "VERB", [["TAM_PROG1", "-"], ["AGR_3_SING", "-"]], "VERB"]
CAN = ["sür", "VERB", [["ABILITY", "VERB"], ["TAM_AOR", "-"], ["AGR_1_SING", "-"]], "VERB"]
PUNCT = {".", "!", "?", ",", ";", ":", '"', "“", "”", "—"}


def bare(paths, roots, pos):
    return next((k for k in paths if parse(k) in [[r, pos, [], pos] for r in roots]), None)


def participle(path):
    """Known competing personal possessive/copular readings of the ability participle."""
    _, _, ev, final = path
    if len(ev) < 3 or ev[0] != ["ABILITY", "VERB"] or ev[1] not in (
            ["PART_AOR", "NOUN"], ["PART_AOR", "ADJ"]):
        return False
    tail = ev[2:]
    base = ev[1][1]
    if base == "ADJ" and tail[:1] == [["ZERO_NOUN", "NOUN"]]:
        base, tail = "NOUN", tail[1:]
    return ((base == final == "NOUN" and tail == [["POSS_1_SING", "-"]])
            or (final == "VERB" and tail == [["COP_PRESENT", "VERB"], ["AGR_1_SING", "-"]]))


def inspect(words, index, inventories):
    if not 0 <= index < len(words) or len(words) != len(inventories):
        raise ValueError("Bağlam ve hedef uyuşmuyor")
    targets = pairs(inventories[index])
    result = dict(selected=None, pairs=targets, predicate_roots=[], competing_keys=[], witnesses={})

    def stop(reason):
        return dict(result, reason=reason)

    if len(targets) != 1:
        return stop("tek_tam_cift_yok")
    pair = targets[0]
    root = parse(pair["acc"])[0]
    if root not in VEHICLES:
        return stop("arac_kapsami_disinda")
    if any(parse(k)[0] != root for k in inventories[index]):
        return stop("hedefte_rakip_kok")
    j = index + 1
    if j >= len(words) or not inventories[j]:
        return stop("bitisik_fiil_yok")
    paths = {k: parse(k) for k in inventories[j]}
    roots = sorted({(p[0], p[1]) for p in paths.values()})
    result["predicate_roots"] = [list(r) for r in roots]
    if ("sür", "VERB") not in roots:
        return stop("bitisik_sur_fiili_yok")
    if roots != [("sür", "VERB")]:
        result["competing_keys"] = [k for k, p in paths.items() if p[:2] != ["sür", "VERB"]]
        return stop("fiilde_rakip_kok")
    if any(e.startswith(("PASS", "CAUS", "VOICE_")) for p in paths.values() for e, _ in p[2]):
        return stop("etken_cati_belirsiz")
    proof = {}
    if INF in paths.values():
        if any(p != INF for p in paths.values()):
            return stop("fiilimside_rakip_zincir")
        aux = j + 1
        if (aux >= len(words) or not inventories[aux] or
                any(parse(k) != TRY for k in inventories[aux])):
            return stop("calismak_zinciri_belirsiz")
        if aux+1 < len(words) and words[aux+1] not in PUNCT:
            return stop("yuklem_siniri_yok")
        # License a clause-initial object or a preceding lexical adverb (optionally Bu/Şu).
        start = index
        if start and words[start-1] not in PUNCT:
            adv = next((k for k in inventories[start-1] if parse(k)[1:] == ["ADV", [], "ADV"]), None)
            if not adv:
                return stop("sol_baglam_acik_degil")
            start -= 1
            proof[start] = adv
            if start and words[start-1] not in PUNCT:
                det = bare(inventories[start-1], ("bu", "şu"), "DET")
                if not det:
                    return stop("sol_baglam_acik_degil")
                start -= 1
                proof[start] = det
        if start and words[start-1] not in PUNCT:
            return stop("sol_baglam_acik_degil")
        key = next(k for k, p in paths.items() if p == INF)
        proof[aux] = inventories[aux][0]
        frame = "yonelmeli_fiilimsi_calismak"
    elif CAN in paths.values():
        # A participle by itself supplies no positive witness. Require the whole
        # first-person clause and record every competing same-root chain.
        result["competing_keys"] = [k for k, p in paths.items() if p != CAN]
        if any(not participle(paths[k]) for k in result["competing_keys"]):
            return stop("cekimli_fiilde_lisanssiz_zincir")
        if index < 2 or (index > 2 and words[index-3] not in PUNCT):
            return stop("ozne_belirleyici_cercevesi_yok")
        pron = bare(inventories[index-2], ("ben",), "PRON")
        det = bare(inventories[index-1], ("bu", "şu"), "DET")
        if not pron or not det:
            return stop("ozne_belirleyici_cercevesi_yok")
        if j+1 < len(words) and words[j+1] not in PUNCT:
            return stop("yuklem_siniri_yok")
        proof.update({index-2: pron, index-1: det})
        key = next(k for k, p in paths.items() if p == CAN)
        frame = "ben_belirleyici_arac_yeterlik"
    else:
        return stop("desteklenen_fiil_zinciri_yok")
    proof.update({index: pair["acc"], j: key})
    return dict(result, reason=frame, selected=pair["acc"], witnesses={str(i): k for i, k in proof.items()})
