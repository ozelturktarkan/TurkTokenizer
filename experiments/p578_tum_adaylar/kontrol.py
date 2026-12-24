"""Başlatıcıda çalışacak sentetik karşı örnekler."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p577_ek_karar_ve_ikileme.kontrol import tests as earlier
from .hazirla import require
from .kural import Word, ARMS, compare, difference, path


def tests():
    done = ["P577 · " + x for x in earlier()]

    def check(label, ok):
        require(ok and label not in done, label)
        done.append(label)

    def key(root, pos, *tags, end=None):
        return pack([root, pos, [[x,"-"] for x in tags], end or pos])

    def w(raw, pos, *tags, root=None, end=None):
        k = key(root or raw, pos, *tags, end=end)
        return Word(raw, k, (k,))

    def pick(raw, keys, left=(), right=(), ids=None, protected=False, reverse=False):
        if ids is None:
            ids = [[[i+1]] for i in range(len(keys))]
        choices = [dict(key=k,paths=p) for k,p in zip(keys,ids,strict=True)]
        return compare(Word(raw,keys[0],tuple(keys)), choices[::-1] if reverse else choices,
                       left, right, {keys[0]:1000}, protected)

    first = w("benim","PRON","CASE_GEN",root="ben")
    obj = w("ona","PRON","CASE_DAT")
    verb = w("benzer","VERB","TAM_AOR","AGR_3_SING")
    keys = (key("izle","VERB","TAM_AOR","AGR_1_SING"),
            key("iz","NOUN","NUMBER_PL","POSS_3_SING"), key("iz","NOUN","NUMBER_PL","POSS_1_SING"))
    args = ("izlerim", keys, [first], [obj,verb])
    best = pick(*args)
    check("Üçüncü aday ve açık kişi", best["arms"] == list(ARMS) and best["alt"] == keys[2])
    check("Sıradan bağımsız", pick(*args,reverse=True) == best)
    check("Önceki kazanım", not pick(*args,protected=True)["arms"])
    check("Ortak kimlik", not pick(*args,ids=[[[1]],[[2]],[[1]]])["arms"])
    check("Kodlanamaz", not pick(*args,ids=[[[1]],[[2]],[]])["arms"])
    check("Çoklu fiziksel yol", not pick(*args,ids=[[[1]],[[2]],[[3],[4]]])["arms"])
    check("Yalnız tamlayan", pick("izlerim",keys,[first])["arms"] == ["genis"])
    check("Bitişik tekrar", not pick("izlerim",keys,[first],[Word("İzlerim")])["arms"])
    tied = keys + (key("izler","NOUN","POSS_1_SING"),)
    check("Eşit destek korunur", not pick("izlerim",tied,[first],[obj,verb])["arms"])
    check("Yalnız sıklık yetmez", not pick("izlerim",keys)["arms"])
    check("Tek yol", not pick("izlerim",keys[:1])["arms"])

    prep = key("yakın","ADP")
    adj = key("yakın","ADJ")
    noun = w("yol","NOUN")
    check("Üstünlük ve baş", pick("yakın",(prep,adj),[w("en","ADV")],[noun,verb])["alt"] == adj)
    check("Yönelme engeli", not pick("yakın",(prep,adj),[obj],[noun,verb])["arms"])
    future = key("bit","VERB","TAM_FUT","AGR_3_SING")
    part = key("bit","VERB","PART_FUT",end="ADJ")
    aux = w("olursa","VERB","TAM_AOR","COP_COND","AGR_3_SING",root="ol")
    check("Koşullu yardımcı", pick("bitecek",(future,part),right=[aux])["alt"] == part)
    check("Cümle sonu", not pick("bitecek",(future,part),right=[Word(".")])["arms"])
    acc = key("armut","NOUN","CASE_ACC")
    poss = key("armut","NOUN","POSS_3_SING")
    left = [w("ve","CONJ"),w("elma","NOUN")]
    right = [obj,w("katıp","VERB","CONV_IP",end="ADV")]
    check("Sıralı nesne", pick("armudu",(poss,acc),left,right)["alt"] == acc)
    check("Edilgen sınırı", not pick("armudu",(poss,acc),left,
          [obj,w("katılıp","VERB","VOICE_PASS","CONV_IP",end="ADV")])["arms"])
    for a,b,group in ((keys[0],keys[1],"kök"),(prep,adj,"kök türü"),(future,part,"son tür"),
                      (acc,poss,"ek zinciri"),(adj,adj,"aynı")):
        check("Fark · "+group, difference(path(a),path(b)) == group)
    return done
