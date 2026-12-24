"""Yalnız var olan aynı uçtaki çiftleri değerlendirir. Etiket, kimlik ve ham metin almaz."""
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p418_tamlayan_tamlanan.bag import PERSON, THIRD, lower, reading
from .hazirla import require

MODES=("base","agreement","form","cautious")
LABELS={"base":"P440","agreement":"Kişi uyumu","form":"Uyum ve ek kanıtı","cautious":"Geniş erteleme"}


def personal(key):
    lemma,start,events,end=_parse(key)
    if start==end=="PRON" and events==("CASE_GEN",):
        person=PERSON.get(lower(lemma))
        if person and person not in THIRD:
            return person
    return None


def noun_pair(left,right):
    _,start,events,end=_parse(left)
    return (start==end=="NOUN" and events[-1:]==("CASE_GEN",)
            and reading(right).possessive in THIRD)


def decide(pairs, gate, keys, complete, special):
    """special, aynı yüzeyde tek dayanağı kayıtlı özel ilgi eki olan ad anahtarlarıdır."""
    pool=sorted(set(map(tuple,pairs)))
    require(len(pool)==len(pairs),"Tekrarlı çift")
    require(gate in ("hypothesis","supported") or not pool,"Kapalı adreste çift")
    def export(values):
        return [list(v) for v in sorted(values)]
    result=dict(reason="unchanged",pronouns=[],personal_pairs=[],rivals=[],special=[],
                modes={m:export(pool) for m in MODES},applied=False)
    if not pool or gate!="hypothesis" or complete is not True:
        return result
    require(all(l in keys for l,_ in pool),"Tamlayan anahtarı önbellekte eksik")
    pron={k:personal(k) for k in keys if personal(k)}
    # Üçüncü kişi zamirleri ve belirsiz kişi kümeleri bu denetimin dışında.
    if len(set(pron.values()))!=1:
        return result
    result["pronouns"]=sorted(pron)
    rivals={p for p in pool if noun_pair(*p)}
    if not rivals:
        return result
    joint={(l,h) for l,h in pool if l in pron and reading(h).possessive==pron[l]}
    same={lower(_parse(k)[0]) for k in pron}
    evidence={p for p in rivals if p[0] in special and lower(_parse(p[0])[0]) in same
              and _parse(p[0])[2]==("CASE_GEN",)}
    # Bir başka baştaki uyumu ya da yalnızca iki ayrı adayın varlığını kullanma.
    agreed=rivals if joint else set()
    result.update(reason="aligned" if joint else "special" if evidence else "ambiguous",
                  personal_pairs=export(joint),rivals=export(rivals),special=export(evidence))
    for mode,held in (("agreement",agreed),("form",agreed|evidence),("cautious",rivals)):
        result["modes"][mode]=export(set(pool)-held)
    return result
