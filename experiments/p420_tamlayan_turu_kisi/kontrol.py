"""Yalnız kullanıcı koşusu sırasında çalışacak yapay P21 anahtarı sınamaları."""
from copy import deepcopy

from experiments.p418_tamlayan_tamlanan.bag import Word
from experiments.p418_tamlayan_tamlanan.kontrol import key

from .hazirla import require
from .uyum import evaluate, review, MODES


def tests():
    passed = []
    def test(ok, msg):
        require(ok, msg)
        passed.append(msg)

    def w(n, raw, *keys):
        return Word(f"s/{n}", raw, keys, True)

    def deferred(result):
        return {k for k in MODES if result["modes"][k]["state"] == "defer"}

    gen = key("yaz", "CASE_GEN")
    bare = key("yazın")
    pos = key("dil", "POSS_3_SING")
    words = {0: w(0, "Yazın", gen, bare), 1: w(1, "dili", pos)}
    t = evaluate(words, 0, 1, [(gen, pos)], [])
    test(deferred(t) == {"T", "TK"}, "Yalın sözcük ile ilgi adayı birlikte")
    test(not deferred(evaluate({**words, 0: w(0, "yazın", gen)}, 0, 1, [(gen, pos)], [])),
         "Tek ilgi yolu")
    test(not deferred(evaluate({**words, 0: w(0, "yazın", gen, key("başka"))},
                               0, 1, [(gen, pos)], [])), "Yüzeye uymayan yalın kök")
    adj = key("yeni", pos="ADJ")
    distant = {0: words[0], 1: w(1, "yeni", adj), 2: w(2, "dili", pos)}
    test(not deferred(evaluate(distant, 0, 2, [(gen, pos)], [])), "Bitişik olmayan adlar")

    inf = key("çiz", "INF_MAK", pos="VERB", final="NOUN")
    post = key("ile", pos="ADP")
    acc = key("dil", "CASE_ACC")
    adp = {0: w(0, "çizmek", inf), 1: w(1, "ile", gen, post), 2: w(2, "dili", acc, pos)}
    test(deferred(evaluate(adp, 1, 2, [(gen, pos)], [])) == {"T", "TK"}, "Mastar ve ilgeç")
    for idx, value, label in [(0, None, "Sol sınır"), (1, w(1, "ile", gen), "İlgeç yok"),
                              (2, w(2, "dili", pos), "Belirtme yok"),
                              (2, w(2, "dili", pos, key("başka", "CASE_ACC")), "Başka kökte belirtme")]:
        test(not deferred(evaluate({**adp, idx: value}, 1, 2, [(gen, pos)], [])), label)

    owner = key("öğrenci", "NUMBER_PL", "CASE_GEN")
    dat = key("ders", "POSS_3_SING", "CASE_DAT")
    fut = key("başla", "PART_FUT", "ZERO_NOUN", "POSS_3_SING", "CASE_ACC", pos="VERB", final="NOUN")
    subject = {0: w(0, "öğrencilerin", owner), 1: w(1, "dersine", dat), 2: w(2, "başlayacağını", fut)}
    pair = [(owner, dat)]
    result = evaluate(subject, 0, 1, pair, [(owner, fut)])
    test(deferred(result) == {"K", "TK"} and result["person"][0]["kind"] == "same_owner",
         "İki başta aynı tamlayan anahtarı")
    test(not deferred(evaluate(subject, 0, 1, pair, [])), "Kayıtsız uzak ilişki kurulmaz")
    for events, label in [(("VN_MA", "POSS_1_SING"), "Kişi uyuşmazlığı"),
                          (("PART_FUT", "CASE_ACC"), "İyelik yok"),
                          (("VN_MA", "N_AGENT", "POSS_3_SING"), "Türetim araya girdi"),
                          (("VN_GI", "POSS_3_SING"), "Kapsam dışı ad türetimi")]:
        other = key("iste", *events, pos="VERB", final="NOUN")
        case = {**subject, 2: w(2, "örnek", other)}
        test(not deferred(evaluate(case, 0, 1, pair, [(owner, other)])), label)

    pg = key("sen", "CASE_GEN", pos="PRON")
    ng = key("sen", "CASE_GEN")
    pn = key("gel", "VN_MA", "POSS_2_SING", "CASE_ACC", pos="VERB", final="NOUN")
    middle = key("okul")
    noun = key("kapı", "POSS_3_SING", "CASE_DAT")
    data = {0: w(0, "senin", pg, ng), 1: w(1, "okul", middle),
            2: w(2, "kapısına", noun), 3: w(3, "gelmeni", pn)}
    prior = deepcopy(data)
    alt = [(pg, pn)]
    combo = evaluate(data, 0, 2, [(ng, noun)], alt)
    test(deferred(combo) == {"TK"} and combo["person"][0]["kind"] == "pronoun",
         "Ad ile zamir ayrı anahtarlarda")
    test(data == prior and not combo["applied"] and not combo["evidence"], "Girdi ve kanıt korunur")
    test(not deferred(evaluate({**data, 1: w(1, "yeni", adj)}, 0, 2, [(ng, noun)], alt)),
         "İç tamlamayı destekleyen ad yok")
    test(not deferred(evaluate(data, 0, 2, [(ng, noun)], [])), "Zamir tek başına yetmez")
    test(not deferred(evaluate({**data, 3: Word("s/3", "gelmeni", (pn,), False)},
                               0, 2, [(ng, noun)], alt)), "Eksik sağ arama")
    e = dict(owner="s/0", head="s/2", between=["s/1"], phrase="öbek",
             modes={"RF": {"state": "hypothesis"}}, joint_nonfinite_free=[])
    source = dict(support_pairs=[(ng, noun)])
    peer = dict(scope=["multiple_heads", "clause", "inner_role", "opaque_gap"],
                between=["s/1", "s/2"], support_pairs=alt)
    index = {v.position: k for k, v in data.items()}
    def assess(remote):
        return review(e, source, {("s/0", "s/3"): remote}, data, index)
    test(deferred(assess(peer)) == {"TK"}, "Tam kapsam")
    for guard in ("coordination", "chain", "overlap", "multiple_owners", "control", "no_keys"):
        test(not deferred(assess(dict(peer, scope=[*peer["scope"], guard]))), guard)
    test(not deferred(assess(dict(peer, between=["s/2"]))), "Atlanmış konum")
    blocked = dict(e, modes={"RF": {"state": "blocked", "remaining": ["clause"]}})
    test(all(m["state"] == "blocked" for m in review(blocked, source, {}, data, index)["modes"].values()),
         "Önceden kapalı bağlar")
    try:
        evaluate({0: data[0], 2: data[2]}, 0, 2, [(ng, noun)], [])
    except ValueError:
        passed.append("Kayıp ara konum")
    else:
        raise ValueError("Kayıp ara konum")
    return passed
