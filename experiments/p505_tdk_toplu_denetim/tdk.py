"""GTS yanıtını tanım ve örnek saklamadan madde düzeyine indir."""
from urllib.parse import quote
import json
from experiments.p504_tdk_on_sozluk_istem.bag import fold
from experiments.p504_tdk_on_sozluk_istem.sozluk import POS

BASE = "https://sozluk.gov.tr/gts?ara="


def url(word):
    if not (word.isalnum() and len(word)<=50 and fold(word)==word):
        raise ValueError("Tek madde bekleniyor")
    return BASE+quote(word,safe="")


def parse(data):
    rows=json.loads(data.decode("utf-8-sig"))
    if rows=={"error":"Sonuç bulunamadı"}:
        return "NO_RESULT",[]
    if not isinstance(rows,list) or not rows:
        raise ValueError("Bilinen GTS yanıtı yok")
    out=[]
    for r in rows:
        head,ident,senses=r["madde"],str(r["madde_id"]),r["anlamlarListe"]
        flag=str(r.get("ozel_mi","?"))
        if (not isinstance(head,str) or not head.strip() or not ident.isdecimal() or
                flag not in ("0","1","?") or not isinstance(senses,list) or not senses):
            raise ValueError("Madde alanı")
        tags=set()
        for sense in senses:
            attrs=sense.get("ozelliklerListe") or []
            for attr in attrs:
                label=attr["tam_adi"]
                if not isinstance(label,str) or not label.strip():
                    raise ValueError("Tür alanı")
                tags.add(label.strip())
            if str(sense.get("fiil"))=="1":
                tags.add("fiil")
        out.append(dict(id=ident,headword=head,tags=sorted(tags),ozel_mi=flag))
    return "OK",out


def distinct(values):
    return " | ".join(sorted(set(values)))


def assess(word,pos,entry):
    if entry and entry["query"]!=word:
        raise ValueError("Sorgu anahtarı")
    heads=entry["headwords"] if entry else []
    exact=[h for h in heads if fold(h["headword"])==fold(word)]
    tags={t for h in exact for t in h["tags"]}
    mapped={**POS,"fiil":"VERB"}
    types={mapped[t] for t in tags if t in mapped}
    flags={h["ozel_mi"] for h in exact}
    if not entry:
        state="bekliyor"
    elif entry["status"]=="NO_RESULT":
        state="sonuç yok"
    elif not exact:
        state="yazım farklı"
    elif not types or pos not in mapped.values():
        state="eşleme yok"
    elif pos in types:
        state="tür destekli"
    else:
        state="tür farklı"
    return dict(state=state,types=distinct(types),tags=distinct(tags),flags=distinct(flags),
                ids=distinct(h["id"] for h in exact),heads=distinct(h["headword"] for h in heads),
                url=url(word),special_review="1" in flags or "PROPN" in types or pos=="PROPN")
