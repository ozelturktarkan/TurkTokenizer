"""Başlatıcıda çalışacak sentetik karşıt örnekler."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p576_yirmi_alternatif.kontrol import tests as earlier
from .hazirla import require
from .kural import separate
from .izler import partition, views


def tests():
    done = ["P576 · " + v for v in earlier()]

    def check(label, ok):
        require(ok and label not in done, label)
        done.append(label)

    def key(pos, root="hızlı", tags=()):
        return pack([root, pos, [[v, "-"] for v in tags], pos])

    adj, adv = key("ADJ"), key("ADV")

    def vote(raw="Hızlı", old=adj, new=adv, left=(), right=(), votes=("genis",), same=False):
        return separate(raw, old, new, left, right, votes, same)[0]

    check("İlk tekrar", vote(right=["hızlı", "koştu"]) == ("ikileme",))
    check("İkinci tekrar", vote(raw="hızlı", left=["Hızlı"]) == ("ikileme",))
    check("İki komşu", vote(left=["hızlı"], right=["hızlı"]) == ("ikileme",))
    check("Tek sözcük", vote(right=["koştu"]) == ("ek",))
    check("Öbek sınırı", vote(right=[",", "hızlı"]) == ("ek",))
    check("Aralıklı tekrar", vote(left=["ve", "hızlı"]) == ("ek",))
    check("Türkçe büyük harf", vote(raw="İYİ", old=key("ADJ","iyi"), new=key("ADV","iyi"),
                                      right=["iyi"]) == ("ikileme",))
    check("Bağlaç ayrı", vote("ya", key("VERB","ya"), key("CONJ","ya"), right=["ya"]) == ("ek",))
    check("Yapısal yol kilitli", not vote(votes=("yapisal","genis")))
    check("Geniş destek yok", not vote(votes=()))
    check("Eş kimlikler", not vote(same=True))
    check("Tek taraflı kanıt yok", not vote(right=["hızlı"], votes=()))

    # Etiket veya hedef adresi olmadan iki kopyanın birbirini etkilemediğini denetle.
    def span(i):
        return dict(start=i, end=i+5, chosen=adj, keys=[adj,adv], route="MORPH", ids=[1], chosen_ids=[1])

    def offer(left=(), right=()):
        return dict(key=adj, alt=adv, ids=[2], arms=["genis"], same_ids=False, left=left, right=right)

    base = [span(i) for i in (0, 6, 19)]
    trace = partition("Hızlı hızlı koştu. Hızlı", base,
                      {"0": offer(right=["hızlı"]), "1": offer(left=["Hızlı"]), "2": offer()})
    paths = views({"yapisal": base, "genis": []}, trace)
    check("Ana kolda ikileme yok", [s["ids"] for s in paths["ek"]] == [[1],[1],[2]])
    check("Ayrı kolda yalnız ikileme", [s["ids"] for s in paths["ikileme"]] == [[2],[2],[1]])
    check("Taban değişmedi", all(s["ids"] == [1] and s["chosen"] == adj for s in base))
    return done
