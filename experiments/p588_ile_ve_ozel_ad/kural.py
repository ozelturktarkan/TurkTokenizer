"""P587'deki iki adın bağlanması kararını denetle. Girdi yalnız önceki adaylar ve komşulardır."""
from experiments.p587_dort_grup.kural import Word, PL, PASS, P3, LOC
from .hazirla import ARMS


def name_like(w):
    return w.pos=="PROPN" or w.raw.istitle() or w.raw.isupper()


def risky(w, hint, other):
    # Bir büyük harf tek başına özel ad kanıtı sayılmaz.
    return bool(hint and w.pos==w.end=="NOUN" and w.has(PL) and not other.has(PL)
                and name_like(w) and name_like(other))


def role(w):
    return (w.has(PL), tuple(t for t in w.tags if t.startswith(("POSS_", "CASE_"))))


def decide(current, prior, left, right, hint_left, hint_right, paths, prior_ids, locked):
    """İpucu ile değişen bağlaçta gerekirse yalnız P586'nın tekil yoluna dön."""
    l = left[0] if left else Word()
    r, s = (*right, Word(), Word())[:2]
    interval = s.form in {"arasında","arasındaki"} and l.nominal and r.nominal
    suspect = risky(l,hint_left,r) or risky(r,hint_right,l)
    parallel = l.nominal and r.nominal and role(l)==role(r)
    head = bool(s.p and s.p.root=="ara" and s.has(P3) and s.has(LOC))
    passive = r.part and r.has(PASS)
    family = ("aralık" if interval else "edilgen sıfat-fiil" if passive else
              "iki ad" if l.nominal and r.nominal else "diğer")
    decisions = {}
    info = dict(family=family, suspect=suspect, parallel=parallel, head=head,
                hint_left=hint_left, hint_right=hint_right, passive=passive, decisions=decisions)
    reason = ""
    if locked:
        reason = "önceki karar korumalı"
    elif not (current.form==prior.form=="ile" and current.pos==current.end=="CONJ"
              and prior.pos==prior.end=="ADP" and not current.tags and not prior.tags):
        reason = ("edilgen sıfat-fiil önünde ilgeç korunur" if passive and current.pos=="ADP"
                  else "ilgeçten bağlaca yeni geçiş yok")
    elif not interval or not (hint_left or hint_right):
        reason = "aralık için kabul dışı ad desteği yok"
    elif (not prior_ids or paths.get(prior.key)!=[prior_ids] or not paths.get(current.key)
          or any(prior_ids in alternatives for key,alternatives in paths.items() if key!=prior.key)):
        reason = "tek ve ayrık eski yol yok"
    for arm in ARMS:
        change = False
        why = reason
        if not why:
            if suspect:
                why = "özel ad olabilecek çoğul ipucu güvenilmez"
                change = True
            elif arm=="denge" and not (head and parallel):
                why = "aralık başı veya sayı ve iyelik desteği yetersiz"
                change = True
            else:
                why = "aralıkta bağlaç korundu"
        decisions[arm] = dict(arms=[arm] if change else [], key=current.key, reason=why,
                              alt=prior.key if change else "", ids=prior_ids if change else [])
    return info
