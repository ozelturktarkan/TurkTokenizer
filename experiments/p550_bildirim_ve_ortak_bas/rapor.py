"""P550 sonuç ve kaynak notları. Olumsuz değişimler de ayrı gösterilir."""
from experiments.p543_kontrollu_a3.dosya import atomic
from .hazirla import GROUPS,table
from .bag import path


def name(k):
    return {"NOUN":"ad","ADJ":"sıfat-fiil"}.get(path(k).end,path(k).end)


def notes(out):
    targets=table(out/"hedef_10.tsv")
    lines=["# P550 · On kararın dilsel dayanakları","",
        "Öneriler ajan taslağıdır. Kaynakla eşleşme ve dilsel yorum ayrı okunmalı. Etiketler değiştirilmedi."]
    for g in GROUPS:
        lines+=["","## "+g.capitalize()]
        for w in targets:
            lines+=["",f"### {w['phrase']} · {w['address']}","",w["context"],"",
              f"- Kaynak {name(w['gold'])}, P543 A {name(w['first'])}, P549 {name(w['P549'])}.",
              f"- Geniş okuma {name(w['broad'])}, dar öneri {name(w['selected'])}.",
              f"- {w['role'].capitalize()} · {w['reason']}.",
              f"- Karşılaştırılan sözcük veya öbek “{w['head'] or '—'}”."]
            if w["via"]:
                lines.append("- Bağlantı boyunca görülen işaretler · "+w["via"])
            if w["broad"]!=w["selected"]:
                lines.append("- Geniş yorum farklı. Dar kural ilk tercihi korudu.")
    lines+=["","## Kök için ayrı kayıt","",
        "P549’da dört “sandığın” örneğinde geniş öneri “sandık + ilgi” yoluna ulaştı. "
        "Bu dört öneri değişmeden aktarıldı. P550 bunları yeniden ölçmedi ve hedef sayılarına katmadı."]
    atomic(out/"ETIKETLER.md","\n".join(lines)+"\n")


def report(result,out):
    notes(out)
    ctl=result["controls"]
    pv=result["panel"]
    s=ctl["all"]
    m=ctl["groups"]
    p=pv["all"]
    ok=result["preserves_137"] and result["preserves_489"] and result["rebuilds_489"]
    lines=["# P550 · Bildirim, çoğul ad ve ortak baş","",
       f"Üç kayıptan {m['yeni kayıp']['restored']} tanesi geri alındı. Beş açık fırsattan {m['açık fırsat']['gain']} tanesi kazanıldı. "
       f"İki kazanımdan {m['kazanım']['exact']} tanesi korundu.",
       f"Kontrolde {s['exact']}/137 korundu. Toplam {s['after']}/146, P549’a göre {s['gain']} kazanım ve {s['loss']} kayıp.",
       f"Panelde {p['exact']}/489 korundu. Önceki -DIK seçimini devralmadan {p['cold_exact']}/489 yeniden bulundu.",
       "**İki koruma ve yeniden bulma hedefi sağlandı.**" if ok else "**Koruma veya yeniden bulma hedeflerinden en az biri karşılanmadı.**",
       "Etiketler ve üretim seçimi değişmedi.","","## Kontrol ve alt gruplar","",
       "| Grup | Konum | P543 A | P549 | Geniş | P550 dar | Tam korunan | Kazanım | Kayıp | Başka uyuşmazlık |",
       "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    def add(label,v,cols):
        lines.append("| "+label+" | "+" | ".join(str(v[t])for t in cols)+" |")
    fields=("n","P543_A","before","broad_hits","after","exact","gain","loss","other")
    for g in GROUPS:
        add(g.capitalize(),m[g],fields)
    for k,label in (("main","10 hedef"),("other","Diğer kontroller"),("all","Tümü")):
        add(label,ctl[k],fields)
    lines+=["","On hedef 146’nın içinde. Önceki iki kazanım da 137 koruma içinde. Kazanım ve kayıp P549’a göre hesaplandı. "
        f"P543 A’ya göre {s['base_gain']} kazanım ve {s['base_loss']} kayıp var.",
        "","## On konumdaki sonuçlar","",
        "| Örnek | P543 A | P549 | P550 | Kaynak | Sonuç |",
        "|---|---|---|---|---|---|"]
    labels={"kept":"korundu","gain":"kazanıldı","loss":"kaybedildi","miss":"açık","other":"farklı uyuşmazlık"}
    for v in table(out/"hedef_10.tsv"):
        lines.append("| "+v["phrase"]+" | "+" | ".join(name(v[t])for t in ("first","P549","selected","gold"))+
                     " | "+labels[v["from_P549"]]+" |")
    if ctl["losses"]:
        lines+=["","**Kaybedilen kontrol adresleri** · "+", ".join(ctl["losses"])]
    lines+=["","## 515 konum · İki başlangıç","",
        "| Grup | Konum | Önce | Sonra | Anahtar ve kimlik korundu | Kazanım | Kayıp | Kimlik değişti | Yeniden bulundu |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k,label in (("all","Tümü"),("DEV","DEV"),("P225","Web"),("original","İlk 484"),("five","Beş ek"),
                    ("three","Üç sıfat-fiil"),("near","Benzer kontroller"),("absent","Eksik yollar")):
        add(label,pv[k],("n","before","after","exact","gain","loss","id_change","cold_exact"))
    lines+=["","İlk kol P549’u devralır. İkinci kol -DIK için P185’ten başlar, diğer iki deseni korur. "
            f"İki kolda da aynı kalan eski eşleşme sayısı {pv['both_exact']}. Alt gruplar kesişir."]
    for w in table(out/"panel_515.tsv"):
        if w["address"]in pv["changes"] or (w["P185"]!=w["P549"] and "PART_DIK"in w["P549"]):
            lines+=["",f"- {w['raw']} · {w['address']} · {w['cold_reason'] or w['why'] or 'Önceki tercih'} · "+
                    ("iki kolda korundu" if w["preserved"]==w["cold_preserved"]=="True" else "ayrıntılı tabloyu incele")]
    lines+=["","Kaynakla uyuşmayan dilsel yorumlar ayrıca incelenmelidir. "
        "P549’daki dört kök şüphesi bu sayılara eklenmedi. Veriler geliştirme amacıyla daha önce görüldü. "
        "Bağımsız test, eğitim, A2 kalibrasyonu ve BPE karşılaştırması yapılmadı.","",
        "[10 hedef](hedef_10.tsv) · [Bağlam notları](ETIKETLER.md) · [146 kontrol](kontrol_146.tsv) · "
        "[515 panel](panel_515.tsv) · [Dört kök](kok_4.tsv) · [Ölçümler](sonuclar.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
