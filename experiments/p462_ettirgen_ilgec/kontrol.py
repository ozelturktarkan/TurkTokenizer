"""Yapay denetimler yalnız kullanıcı koşusuna aittir."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import ACC, ADP, CAUS, FLAGS, select, sentence
from .hazirla import require


def tests():
    passed = []
    rules = Rules()
    def check(name, ok):
        require(ok and name not in passed, name)
        passed.append(name)

    def key(root, kind, *tags, end=None):
        return json.dumps([root, kind, [[tag, "-"] for tag in tags], end or kind], ensure_ascii=False)
    def word(root, kind="NOUN", *tags):
        return root, [key(root, kind, *tags)]
    def scan(seq, i=1, *, blocked=(), bad=None, jump=None):
        units = [dict(address=f"U/{j}", group=int(j == jump), raw=raw, keys=keys,
                      complete=bool(keys) and bad != j, word=bool(keys))
                 for j, (raw, keys) in enumerate(seq)]
        deny = set(rules.controls) | {f"U/{j}" for j in blocked}
        return sentence(units, deny, rules)[f"U/{i}"]
    def chosen(seq, i=1, **kwargs):
        return scan(seq, i, **kwargs)["shared"]
    def replace(seq, j, value):
        out = list(seq)
        out[j] = value
        return out
    def mode(v, m):
        return select(v["relation"], v["extension"], m)

    pl, p3, p2 = "NUMBER_PL", "POSS_3_SING", "POSS_2_SING"
    imp = ("TAM_IMP", "AGR_2_PLUR")
    tag = "VOICE_CAUS"
    ve, veya = word("ve", "CONJ"), word("veya", "CONJ")
    x = word("renk", "NOUN", p3, ACC)
    y = word("biçim", "NOUN", p3, ACC)
    bare = word("değiş", "VERB", *imp)
    caus = word("değiş", "VERB", tag, "ABILITY", "TAM_AOR", "AGR_2_PLUR")
    pair = [x, veya, y, caus]
    row = scan(pair)
    chosen_pair = row["shared"]
    check("Ettirgen dal", chosen_pair and chosen_pair["branch"] == "K18.2" and chosen_pair["signals"] == list(FLAGS))
    check("Yalnız ilişki", not chosen_pair["applied"] and chosen_pair["case"] == ACC)
    check("Ettirgen anahtar", chosen_pair["head_keys"] == caus[1] and chosen_pair["role"] == "belirtili_nesne")
    check("Ettirgen bileşen", mode(row, CAUS) == chosen_pair and not mode(row, ADP) and not mode(row, "p461"))
    check("Farklı fiil kökü", chosen([x, ve, y, word("büyü", "VERB", tag, *imp)])["mechanism"] == CAUS)
    check("Çatısız fiil", not chosen([x, ve, y, bare]))
    check("Edilgen fiil", not chosen([x, ve, y, word("değiş", "VERB", tag, "VOICE_PASS", *imp)]))
    check("Sıfat-fiil", not chosen([x, ve, y, word("değiş", "VERB", tag, "PART_AOR", "COP_PRESENT", "AGR_2_PLUR")]))
    check("Eksik kişi", not chosen([x, ve, y, word("değiş", "VERB", tag, "TAM_AOR")]))
    mixed = ("deneme", bare[1] + caus[1])
    check("Aynı yolda çatı", chosen([x, ve, y, mixed])["head_keys"] == caus[1])
    split = ("iki", bare[1] + [key("değiş", "VERB", tag, "INF_MAK", end="NOUN")])
    check("İki yoldan çekim üretme", not chosen([x, ve, y, split]))
    check("Ayrılma ve belirtme", not chosen([word("yol", "NOUN", "CASE_ABL"), ve, y, caus]))
    check("Eksik belirtme", not chosen([x, ve, word("alan"), caus]))
    check("Yasaklı baş", not chosen(pair, blocked=[3]))
    check("Eksik sağ aday", not chosen(pair, bad=2))
    check("Öbek sınırı", not chosen(pair, jump=3))
    check("Eylem üzerinden geçme", not chosen([x, ve, y, bare, caus]))
    check("Bağlaç adayı yok", not chosen([x, word("ve"), y, caus]))
    check("Ayrı eylem engeli", not chosen([bare, ve, y, caus]))
    owner = word("çizim", "NOUN", "CASE_GEN")
    first = word("boyut", "NOUN", p3, ACC)
    comma = (",", [])
    seq = [owner, first, comma, *pair]
    def scope(s, **kw):
        return chosen(s, 4, **kw)["detail"]["list_scope"]
    group = scope(seq)
    check("Üçlü liste", group and list(group["members"]) == ["U/1", "U/3", "U/5"] and group["owner"] == "U/0")
    check("Tamlayan eksik", not scope(replace(seq, 0, word("çizim"))))
    check("Yalnız ikili bağ", chosen_pair["detail"]["list_scope"] is None)
    check("Tamlayan kişi farkı", not scope(replace(seq, 1, word("boyut", "NOUN", p2, ACC))))
    check("Virgül zorunlu", not scope(replace(seq, 2, (".", []))))
    check("Liste grup sınırı", not scope(seq, jump=2))
    check("Liste kontrolü", not scope(seq, blocked=[1]))
    alt = ("renk", x[1] + [key("renk", "NOUN", p2, ACC)])
    candidate = chosen(replace(seq, 3, alt), 4)
    check("Liste kişi desteği", candidate["detail"]["list_scope"]["members"]["U/3"] == x[1]
          and len(candidate["left_keys"]) == 2)

    left = ("kayıtları", [key("kayıt", "NOUN", pl, p3), key("kayıt", "NOUN", pl, ACC)])
    right = ("notları", [key("not", "NOUN", pl, p3), key("not", "NOUN", pl, ACC)])
    adp = word("için", "ADP")
    drink = word("iç", "VERB", *imp)
    both = ("için", drink[1] + adp[1])
    inf = ("incelemek", [key("incele", "VERB", "INF_MAK", end="NOUN")])
    obj = ("raporunu", [key("rapor", "ADJ", "ZERO_NOUN", p3, ACC, end="NOUN")])
    phrase = [word("okul"), word("sistem", "NOUN", p3), left, ve, right, both, word("sınıf"), obj, inf]
    def post(j, v):
        return chosen(replace(phrase, j, v), 3)
    record = scan(phrase, 3)
    reading = record["shared"]
    check("İlgeç dalı", reading and reading["mechanism"] == ADP and reading["role"] == "ortak_ilgeç")
    check("İlgeç bileşeni", mode(record, ADP) == reading and not mode(record, CAUS) and not mode(record, "p461"))
    check("İlgeç ve emir", reading["head_keys"] == adp[1] and record["extension"]["imperative_keys"] == drink[1])
    check("Yalın iyelik", reading["case"] is None and reading["left_keys"] == left[1][:1]
          and reading["right_keys"] == right[1][:1])
    check("Ayrı nesne", reading["detail"]["object_control"] == ["U/6", "U/7", "U/8"] and reading["head"] == "U/5")
    check("Yalnız ilgeç", post(5, adp)["head_keys"] == adp[1])
    check("Yalnız emir", not post(5, ("için", drink[1])))
    check("Farklı ilgeç", not post(5, word("kadar", "ADP")))
    check("Emir sonu", not chosen(phrase[:6], 3))
    check("Sol ad belirtme", not post(2, x))
    check("Sağ ad belirtme", not post(4, y))
    check("İyelikte kişi", not post(4, word("not", "NOUN", p2)))
    check("Belirtme adayı gerekmez", chosen([*phrase[:2], word("kayıt", "NOUN", p3), veya,
          word("not", "NOUN", p3), *phrase[5:]], 3)["mechanism"] == ADP)
    check("Tamlanan desteği", not post(1, word("sistem")))
    check("Nesne olmadan", not post(7, word("rapor")))
    check("Mastar olmadan", not post(8, bare))
    check("İlgeç sınırı", not chosen(phrase, 3, jump=5))
    check("İlgeç kontrolü", not chosen(phrase, 3, blocked=[6]))
    check("Sağ bağlam kontrolü", not chosen(phrase, 3, bad=8))
    check("Noktalama engeli", not post(6, comma))
    check("Başlar çatışınca ertele", not select(record["relation"], {ADP: reading, CAUS: chosen_pair}, "ortak"))
    opener = word("aç", "VERB", *imp)
    base = scan([x, veya, y, opener])
    check("Eski bağı koru", all(mode(base, m) == base["shared"] for m in ("p461", CAUS, ADP, "ortak"))
          and base["shared"]["mechanism"] == "p461")
    check("Eski bağ önceliği", select(base["relation"], {ADP: reading, CAUS: chosen_pair}, "ortak") == base["shared"])
    abl = word("kaynak", "NOUN", "CASE_ABL")
    dest = word("hedef", "NOUN", "CASE_DAT")
    gap = chosen([abl, veya, abl, dest, word("ekle", "VERB", *imp)])
    check("Eski yönelme", gap and gap["role"] == "kaynak" and gap["detail"]["gap"] == ["U/3"])
    return passed
