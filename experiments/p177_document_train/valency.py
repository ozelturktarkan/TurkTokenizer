"""Require positive surface evidence of an active lexical predicate for UD objects."""
from collections import defaultdict
from functools import lru_cache
import re

from experiments.p177_document_train.sources import ACC, lower
from stable_p21 import ROOT

PREDICATES=set(("al ver gör bil bul duy oku yaz öğren çöz tanı kullan seç kazan kaybet incele anlat açıkla "
    "savun destekle reddet kabul_et tamamla taşı içer kapsa işle barındır oluştur göster yansıt yönet "
    "üstlen bırak dene hazırla yap izle koru paylaş karşıla önle araştır belirle belirt söyle vurgula "
    "sat al kullan tüket arttır artır azalt geliştir değiştir kaldır düzenle başlat sürdür bitir getir "
    "götür keşfet tanıt yayınla yayımla imzala değerlendir üret çiz kır kur öde çek aç kapat unut hatırla "
    "anla duyur sun denetle eğit etkile hedefle bekle beğen kazandır kaydet elde_et").split())
READERS=[ROOT/"data/a1a2a3-sources-v1"/n/f"tr_{n.lower()}-ud-train.conllu" for n in ("BOUN","IMST")]


@lru_cache(maxsize=1)
def predicates():
    evidence=defaultdict(set)
    for file in READERS:
        with file.open(encoding="utf8") as stream:
            for line in stream:
                t=line.rstrip().split("\t")
                if len(t)!=10 or not t[0].isdigit() or not t[1].isalpha():
                    continue
                raw,lemma=lower(t[1]),lower(t[2])
                active=(t[3]=="VERB" and lemma in PREDICATES and "Voice=" not in t[5] and
                        (any(f in t[5] for f in ("Tense=","Mood=","VerbForm=","Aspect="))))
                evidence[raw].add(lemma if active else "")
    return {w for w,v in evidence.items() if "" not in v and len(v)==1}


def clear_object(words,i):
    # A disambiguated UD obj annotation plus an overt neighbouring transitive
    # verb. An intervening lexical noun or clause boundary invalidates the link.
    pred=predicates()
    right=[lower(w) for w in words[i+1:i+4]]
    if right and right[0] in {"de","da","daha","tekrar","yeniden","iyice","henüz","artık"}:
        right=right[1:]
    if not right or right[0] not in pred:
        return False
    # Genitive possessors with an explicitly singular noun can also be subjects
    # of active transitive verbs. The existing scope cannot disambiguate these.
    if i and lower(words[i-1]).endswith(("nın","nin","nun","nün")):
        return False
    return True


def supported_context(words,i,side,proof):
    if any("yönlendirme" in lower(w) for w in words):
        return False
    if not proof.startswith("UD_"):
        return True
    if side==ACC:
        return clear_object(words,i)
    if clear_object(words,i):
        return False
    right=[lower(w) for w in words[i+1:]]
    if right[:1] in (["kim"],["hangi"]) and any(w.startswith(("koy","alacak","verecek","seçecek")) for w in right[1:]):
        return False
    return True
