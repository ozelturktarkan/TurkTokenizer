"""Constructed minimal pairs; displayed separately from natural TRAIN evidence."""
import json
from experiments.p172_talep.rules import ARMS, compare


def check():
    def key(root, pos, events=(), final=None):
        return json.dumps([root, pos, list(events), final or pos], ensure_ascii=False)

    def noun_pair(root):
        return {k: key(root, "NOUN", [(event, "-")]) for k, event in
                (("acc", "CASE_ACC"), ("poss", "POSS_3_SING"))}

    gen = key("kurul", "NOUN", [("CASE_GEN", "-")])
    vn = [("VN_MA", "NOUN"), ("POSS_3_SING", "-")]
    acc = ("CASE_ACC", "-")
    conjunction = key("da", "CONJ")
    cases = []

    def example(name, expected, word="karşılaması", root="karşıla", events=vn, following="da",
                target="talebi", noun="talep", alternatives=(), owner=True, particle_keys=None):
        pair = noun_pair(noun)
        predicate = key(root, "VERB", events, "NOUN")
        marker = [conjunction] if particle_keys is None else particle_keys
        words = ["kurulun", target, word, following]
        keys = [[gen] if owner else [], list(pair.values()), [predicate, *alternatives], marker]
        observed = compare(words, 1, keys, pair, {"bırak"})
        votes = [observed["arms"][arm]["withheld"] for arm in ARMS]
        if votes != list(expected):
            raise AssertionError((name, expected, votes))
        cases.append({"name": name, "expected": list(map(bool, expected)), "observed": votes})

    example("Tek köklü karşıla, hâl eki ve talep", [0, 1, 0, 1],
            word="karşılamasını", events=[*vn, acc], following="bekledik", particle_keys=[])
    example("Bilinen bırak fiili ve ayrı da", [0, 0, 1, 1], word="bırakması", root="bırak",
            target="görevi", noun="görev")
    example("Tek köklü karşıla ve ayrı da", [0, 0, 0, 1])
    example("Aynı ses dizisi, ad kökünden türeyen ek yol", [0, 0, 0, 0],
            alternatives=[key("karşı", "NOUN", [("MAKE", "VERB"), *vn], "NOUN")])
    example("Ayrı da var, nesne çerçevesi yok", [0]*4, word="düşmesi", root="düş")
    example("Fiilimside bitişik bulunma eki", [0, 1, 0, 1], word="karşılamasında",
            events=[*vn, ("CASE_LOC", "-")], following="etkili", particle_keys=[])
    example("Nesne kapsamı dışında karşıla", [0]*4, target="konuğu", noun="konuk")
    example("Bağlaçtan önce virgül", [0]*4, following=",", particle_keys=[])
    example("Eklenmiş bulunma hâli yüzeyi, ayrı bağlaç yok", [0]*4,
            following="yazıda", particle_keys=[key("yazı", "NOUN", [("CASE_LOC", "-")])])
    example("Ayrı de, rakip fiil okuması", [0]*4, following="de",
            particle_keys=[key("de", "CONJ"), key("de", "VERB")])
    example("Edilgen fiilimsi", [0]*4, word="karşılanması", events=[("PASSIVE", "VERB"), *vn])
    example("Tamlayan yolu yok", [0]*4, owner=False)
    example("P171'in ayrılma hâlli bırak yolu", [1]*4, word="bırakmasından", root="bırak",
            target="görevi", noun="görev", events=[*vn, ("CASE_ABL", "-")],
            following="sonra", particle_keys=[])
    return cases
