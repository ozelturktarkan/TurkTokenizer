"""Önceki kaybı geri almayı, ilk seçimi korumayı ve bağ konumunu birbirinden ayır."""
from experiments.p543_kontrollu_a3.dosya import atomic
from .hazirla import table
from .bag import path


def target_name(k):
    return {"NOUN":"ad","ADJ":"sıfat-fiil"}.get(path(k).end,path(k).end)


def notes(out,rows,types):
    lines=["# P552 · Koşul bağlantıları","",
        "Hedef bağlar dilsel inceleme taslağıdır. Yerel eylemin ve çekimli yüklemin kaynak konumu, "
        "yüzeyi ve adayları ayrı denetlenir. Kaynak yolunun adaylar arasında bulunması tek çözümleme seçildiği anlamına gelmez."]
    for w in rows:
        k=w["address"]
        lines+=["",f"## {w['phrase']} · {k}","",w["context"],"",w["note"]]
        if w["scope_review"]=="True":
            lines.append("Koşulun kapsamı ayrıca incelenmeli.")
        lines+=["",f"- İlk tür {target_name(w['first'])}, P552 {target_name(w['selected'])}, kaynak {target_name(w['gold'])}.",
                f"- P551 kuralının yüklem adayı “{w['prior_raw'] or '—'}” ({w['prior_address'] or '—'}).",
                f"- {w['reason']}. Geçilen iç virgül sayısı {w['bridges']}."]
        for name,col in (("Yerel eylem","local"),("Çekimli yüklem","outer")):
            exp=w[col+"_ref"]
            observed=w[col+"_raw"]
            if exp:
                status=("kaynak yolu da bulundu" if w[col+"_path"]=="True" else
                        "konum doğru, kaynak yolu yok" if w[col+"_ok"]=="True" else "konum eşleşmedi")
            else:
                status="açık yüklem önerilmedi" if w["abstained"]=="True" else "eksilti doğrulanmadı"
            lines.append(f"- {name} için beklenen “{w[col+'_word'] or '—'}” ({exp or '—'}), bulunan "
                f"“{observed or '—'}” ({w[col+'_address'] or '—'}). Sonuç · {status}.")
        if k in types:
            row=types[k]
            lines.append(f"- P547 son seçiminden başlandığında {target_name(row['later'])} → {target_name(row['retry'])}.")
    lines+=["","## Koşul dışındaki dört kontrol",""]
    for w in table(out/"ayri_4.tsv"):
        lines.append(f"- {w['phrase']} · {w['address']} · {w['change']}")
    atomic(out/"BAGLANTILAR.md","\n".join(lines)+"\n")


def report(result,out):
    rows=table(out/"takdirde_21.tsv")
    notes(out,rows,{w["address"]:w for w in table(out/"tur_18.tsv")})
    f=result["focus"]
    m=f["all"]
    t=f["types"]
    ct=result["controls"]
    c=ct["all"]
    pv=result["panel"]
    lines=["# P552 · Koşul, yüklem ve tür","",
        f"Açık yüklem beklenen 20 konumda P551 kuralı {m['old_hits']}/20, P552 {m['outer_hits']}/20. "
        f"Yerel eylem {m['local_hits']}/21. Eksiltili soruda doğru erteleme {m['deferred']}/1.",
        f"18 ek konumda ilk seçimden {t['first_kept']}/18 korundu. P547’nin son seçiminden başlandığında "
        f"{t['retry_recovered']}/18 geri kazanıldı.",
        f"Kontrol {c['exact']}/142, iki başlangıçta ortak panel koruması {pv['both_exact']}/489.","",
        "## Yüklem ve yerel eylem","",
        "| Grup | Yerel konum | Yerel kaynak yolu | P551 yüklem | P552 yüklem | Yüklem kaynak yolu | Hedef tür |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for label,q in [("Ek",f["extra"]),("Önceki üç",f["overlap"]),("Toplam",m),*f["groups"].items(),
                    ("Kapsamı tartışmalı üçü hariç",f["clear"])]:
        def outer(name):
            return f"{q[name]}/{q['explicit']}" if q["explicit"] else "—"
        lines.append(f"| {label} | {q['local_hits']}/{q['n']} | {q['local_paths']}/{q['n']} | "
              f"{outer('old_hits')} | {outer('outer_hits')} | {outer('outer_paths')} | {q['type_hits']}/{q['n']} |")
    lines+=["",f"P551 aramasına göre {m['gained']} yeni doğru yüklem konumu ve {m['lost']} kayıp var. "
        f"Başlangıç yolundan tam hedef eşleşmesi {m['key_hits']}/21. Yerel yol ve yüklem yolu veya beklenen "
        f"erteleme de hesaba katıldığında birlikte eşleşen {m['joint']}/21.",
        "Eksiltili soru 20 açık yüklemin dışında. İki koşul aynı cümlede ortak yükleme bağlanıyor. "
        "Bağ referansları ajan taslağıdır. Aday yolunun bulunması ve konum eşleşmesi ayrı raporlanır.","",
        "## 18 eski kayıpta iki başlangıç","",
        "| Başlangıç | Girişte tam eşleşme | P551 kuralı | P552 tam yol | P552 tür |","|---|---:|---:|---:|---:|",
        f"| P547 öncesi | {t['initial']} | {t['base_first']} | {t['first_kept']} | {t['first_type']} |",
        f"| P547 sonrası | {t['historical']} | {t['base_retry']} | {t['retry_recovered']} | {t['retry_type']} |","",
        f"İki başlangıç {t['same']}/18 konumda aynı yola ulaştı. Eski karşılaştırmanın iki yolunda "
        "fiziksel kimlikler aynı. P547’deki kayıplardan seçilmiş 16 ranker_fit ve iki fit kaydı genel başarı ölçüsü vermez.","",
        "## Koruma","",
        f"Kontrolde {c['after']}/146 eşleşme, {c['gain']} kazanım ve {c['loss']} kayıp var. "
        f"Dört ayrı uyuşmazlıkta {ct['separate']['after']}/4 eşleşme var. "
        f"Üç önceki koşul 142 korumanın içinde. Bu üçünde yüklem konumu {f['overlap']['outer_hits']}/3.",
        "- Değişen kontrol seçimleri · "+(", ".join(ct["changes"])or "yok"),"",
        "| Panel | Konum | P551 | P552 | Korunan | Baştan korunan |","|---|---:|---:|---:|---:|---:|"]
    for label,key in (("DEV","DEV"),("P225 web","P225"),("Toplam","all"),("Aday eksiği (dahil)","absent")):
        p=pv[key]
        lines.append(f"| {label} | {p['n']} | {p['before']} | {p['after']} | {p['exact']} | {p['cold_exact']} |")
    lines+=["",f"En az bir başlangıçta farklılaşan panel kararı {len(pv['changes'])}/515. "
        f"Koşul araması en az bir başlangıçta {pv['scope_count']} panel konumunda çalıştı. "
        "Koruma aynı anahtar ve fiziksel diziyi gerektirir. Aday eksikleri seçici hatası sayılmaz.",
        "Geliştirme denetimi. Eğitim, kalibrasyon, etiket değişikliği, üretim güncellemesi ve kapalı TEST kullanımı yok.","",
        "[Bağlar](BAGLANTILAR.md) · [21 koşul](takdirde_21.tsv) · [18 tür karşılaştırması](tur_18.tsv) · "
        "[Adımlar](aday_izleri.tsv) · [Kontrol](kontrol_146.tsv) · [Dört ayrı kayıt](ayri_4.tsv) · "
        "[Panel](panel_515.tsv) · [Ölçümler](sonuclar.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
