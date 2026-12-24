"""Constructed minimal pairs; no reviewed sentence or reference is read here."""
import json

from experiments.p173_vehicle_object.rule import CAN, INF, TRY, inspect


def key(path):
    return json.dumps(path, ensure_ascii=False, separators=(",", ":"))


def check():
    def noun(lemma, suffix):
        return key([lemma, "NOUN", [[suffix, "-"]], "NOUN"])

    obj = [noun("minibüs", "CASE_ACC"), noun("minibüs", "POSS_3_SING")]
    pron = [key(["ben", "PRON", [], "PRON"])]
    det = [key(["şu", "DET", [], "DET"])]
    can, inf, aux = [key(CAN)], [key(INF)], [key(TRY)]
    part = key(["sür","VERB",[["ABILITY","VERB"],["PART_AOR","NOUN"],["POSS_1_SING","-"]],"NOUN"])
    other = key(["sürü", *CAN[1:]])
    passive = key(["sür","VERB",[["VOICE_PASS","VERB"], *CAN[2]],"VERB"])
    future = key(["sür","VERB",[["TAM_FUT","-"],["AGR_3_SING","-"]],"VERB"])
    subject = [key(["sen", "PRON", [], "PRON"])]
    words = ["Ben", "şu", "minibüsü", "sürebilirim", "."]
    infinitive = ["Minibüsü", "sürmeye", "çalışıyor", "."]
    fixtures = [
        ("uyumlu_ozne", words, 2, [pron, det, obj, can, []], True),
        ("ayni_kok_ortac", words, 2, [pron, det, obj, can+[part], []], True),
        ("yalniz_ortac", words, 2, [pron, det, obj, [part], []], False),
        ("uyumsuz_ozne", ["Sen", *words[1:]], 2, [subject, det, obj, can, []], False),
        ("eksik_belirleyici", words, 2, [pron, [], obj, can, []], False),
        ("rakip_fiil_koku", words, 2, [pron, det, obj, can+[other], []], False),
        ("rakip_hedef_koku", words, 2, [pron, det, obj+[noun("başka","CASE_ACC")], can, []], False),
        ("edilgen_alternatif", words, 2, [pron, det, obj, can+[passive], []], False),
        ("rakip_cekim", words, 2, [pron, det, obj, can+[future], []], False),
        ("yuklemden_sonra_isim", words[:-1]+["kişi"], 2, [pron, det, obj, can, []], False),
        ("eksik_iyelik_yolu", words, 2, [pron, det, obj[:1], can, []], False),
        ("arac_disinda", words[:2]+["turu"]+words[3:], 2,
         [pron, det, [noun("tur","CASE_ACC"), noun("tur","POSS_3_SING")], can, []], False),
        ("tam_fiilimsi", infinitive, 0, [obj, inf, aux, []], True),
        ("fiilimside_rakip_kok", infinitive, 0, [obj, inf+[noun("sürme","CASE_DAT")], aux, []], False),
        ("fiilimside_cekimli_alternatif", infinitive, 0, [obj, inf+can, aux, []], False),
        ("yardimci_fiilde_rakip_kok", infinitive, 0, [obj, inf, aux+[other], []], False),
        ("araya_noktalama", ["Minibüsü", ",", *infinitive[1:]], 0, [obj, [], inf, aux, []], False),
        ("eksik_envanter", infinitive, 0, [obj, [], aux, []], False),
    ]
    for name, tokens, idx, keys, support in fixtures:
        outcome = inspect(tokens, idx, keys)
        if outcome["selected"] != (obj[0] if support else None):
            raise ValueError("Sentetik kontrol başarısız " + name)
        if support and any(k not in keys[int(i)] for i,k in outcome["witnesses"].items()):
            raise ValueError("Envanter dışı tanık " + name)
    return [f[0] for f in fixtures]
