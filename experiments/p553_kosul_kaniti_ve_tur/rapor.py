"""Önceki kaybı geri almayı, ilk seçimi korumayı ve bağ konumunu birbirinden ayır."""
from experiments.p543_kontrollu_a3.dosya import atomic
from .hazirla import table
from .bag import path


def target_name(k):
    return {"NOUN":"ad","ADJ":"sıfat-fiil"}.get(path(k).end,path(k).end)


def notes(out,rows,types):
    evidence={w["address"]:w for w in table(out/"kanit_21.tsv")}
    lines=["# P553 · Koşul bağlantıları","",
        "Hedef bağlar dilsel inceleme taslağıdır. Yerel eylemin ve çekimli yüklemin kaynak konumu, "
        "yüzeyi ve adayları ayrı denetlenir. Kaynak yolunun adaylar arasında bulunması tek çözümleme seçildiği anlamına gelmez."]
    for w in rows:
        k=w["address"]
        lines+=["",f"## {w['phrase']} · {k}","",w["context"],"",w["note"]]
        if w["scope_review"]=="True":
            lines.append("Koşulun kapsamı ayrıca incelenmeli.")
        lines+=["",f"- İlk tür {target_name(w['first'])}, P553 {target_name(w['selected'])}, kaynak {target_name(w['gold'])}.",
                f"- P552 kuralının yüklem adayı “{w['prior_raw'] or '—'}” ({w['prior_address'] or '—'}).",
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
        v=evidence[k]
        lines.append(f"- Tür kararı · {v['reason']}.")
        if v["repair"]:
            lines.append("- Yüklem kanıtı · "+v["repair"])
        if v["support"]:
            lines.append("- Virgülsüz tür kanıtı · "+v["support"])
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
    change=f["decisions"]
    adj="korundu" if change["protected_adj"] else "korunamadı"
    g=change["gaps"]
    u=change["plain"]
    a=change["added"]
    lines=["# P553 · Üç yüklem ve 13 virgülsüz tür kararı","",
        f"Önceki üç eksikte kaynak yoluyla bulunan yüklem {g['fixed']}/3. "
        f"Virgülsüz 13 eski yanlışta doğru türe dönen {u['type_hits']}/13, tam yol {u['both']}/13.",
        f"“İstedikleri” sıfat-fiili {adj}. Önceki 17 yüklemden {change['prior_kept']}/17 korundu.",
        f"Açık yüklem beklenen 20 konumda P552 kuralı {m['old_hits']}/20, P553 {m['outer_hits']}/20. "
        f"Yerel eylem {m['local_hits']}/21. Eksiltili soruda doğru erteleme {m['deferred']}/1.",
        f"18 ek konumda ilk seçimden {t['first_kept']}/18 korundu. P547’nin son seçiminden başlandığında "
        f"{t['retry_recovered']}/18 geri kazanıldı.",
        f"Kontrol {c['exact']}/142, iki başlangıçta ortak panel koruması {pv['both_exact']}/489.","",
        "## Önceki üç erteleme","",
        "| Koşul | Beklenen | Bulunan | Kaynak çekimi | Kararı destekleyen kanıt |",
        "|---|---|---|---|---|"]
    for w in table(out/"eksik_3.tsv"):
        status="bulundu" if w["outer_path"]=="True" else "doğrulanmadı"
        lines.append(f"| {w['phrase']} | {w['expected']} | {w['predicate'] or '—'} | {status} | {w['repair'] or w['reason']} |")
    lines+=["","## P547 son seçiminden geri kazanılan tam yollar","",
        "| Grup | Konum | P552 | Yalnız bağ | Yalnız tür | Birlikte |","|---|---:|---:|---:|---:|---:|"]
    for label,q in (("Üç erteleme",g),("Virgülsüz",u),("18 eski kaybın tamamı",a)):
        lines.append(f"| {label} | {q['n']} | {q['base']} | {q['link']} | {q['type']} | {q['both']} |")
    lines+=["",f"P552’nin eski yanlıştan düzelttiği seçimlerden {change['prior_retry_kept']}/1 korundu. "
        f"Ek kazanım {a['gain']}, kayıp {a['loss']}. 18 kayda önceki geri kazanım ve eksiltili soru da dahil.",
        "- Virgülsüz 13 kayıtta açık adresler · "+(", ".join(u["unresolved"]) or "yok"),
        "- Tüm 18 kayıtta açık adresler · "+(", ".join(a["unresolved"]) or "yok"),
        "- Kaynak yüklem yolu doğrulanmadan değişenler · "+(", ".join(change["switch_without_evidence"]) or "yok"),
        "- Kaybedilen yerel bağlar · "+(", ".join(change["local_lost"]) or "yok"),"",
        "## Yüklem ve yerel eylem","",
        "| Grup | Yerel konum | Yerel kaynak yolu | P552 yüklem | P553 yüklem | Yüklem kaynak yolu | Hedef tür |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for label,q in [("Ek",f["extra"]),("Önceki üç",f["overlap"]),("Toplam",m),*f["groups"].items(),
                    ("Kapsamı tartışmalı üçü hariç",f["clear"])]:
        def outer(name):
            return f"{q[name]}/{q['explicit']}" if q["explicit"] else "—"
        lines.append(f"| {label} | {q['local_hits']}/{q['n']} | {q['local_paths']}/{q['n']} | "
              f"{outer('old_hits')} | {outer('outer_hits')} | {outer('outer_paths')} | {q['type_hits']}/{q['n']} |")
    lines+=["",f"P552 aramasına göre {m['gained']} yeni doğru yüklem konumu ve {m['lost']} kayıp var. "
        f"Başlangıç yolundan tam hedef eşleşmesi {m['key_hits']}/21. Yerel yol ve yüklem yolu veya beklenen "
        f"erteleme de hesaba katıldığında birlikte eşleşen {m['joint']}/21.",
        "Eksiltili soru 20 açık yüklemin dışında. İki koşul aynı cümlede ortak yükleme bağlanıyor. "
        "Bağ referansları ajan taslağıdır. Aday yolunun bulunması ve konum eşleşmesi ayrı raporlanır.","",
        "## 18 eski kayıpta iki başlangıç","",
        "| Başlangıç | Girişte tam eşleşme | P552 kuralı | P553 tam yol | P553 tür |","|---|---:|---:|---:|---:|",
        f"| P547 öncesi | {t['initial']} | {t['base_first']} | {t['first_kept']} | {t['first_type']} |",
        f"| P547 sonrası | {t['historical']} | {t['base_retry']} | {t['retry_recovered']} | {t['retry_type']} |","",
        f"İki başlangıç {t['same']}/18 konumda aynı yola ulaştı. Eski karşılaştırmanın iki yolunda "
        "fiziksel kimlikler aynı. P547’deki kayıplardan seçilmiş 16 ranker_fit ve iki fit kaydı genel başarı ölçüsü vermez.","",
        "## Koruma","",
        f"Kontrolde {c['after']}/146 eşleşme, {c['gain']} kazanım ve {c['loss']} kayıp var. "
        f"Dört ayrı uyuşmazlıkta {ct['separate']['after']}/4 eşleşme var. "
        f"Üç önceki koşul 142 korumanın içinde. Bu üçünde yüklem konumu {f['overlap']['outer_hits']}/3.",
        "- Değişen kontrol seçimleri · "+(", ".join(ct["changes"])or "yok"),"",
        "| Panel | Konum | P552 | P553 | Korunan | Baştan korunan |","|---|---:|---:|---:|---:|---:|"]
    for label,key in (("DEV","DEV"),("P225 web","P225"),("Toplam","all"),("Aday eksiği (dahil)","absent")):
        p=pv[key]
        lines.append(f"| {label} | {p['n']} | {p['before']} | {p['after']} | {p['exact']} | {p['cold_exact']} |")
    lines+=["",f"En az bir başlangıçta farklılaşan panel kararı {len(pv['changes'])}/515. "
        f"Koşul araması en az bir başlangıçta {pv['scope_count']} panel konumunda çalıştı. "
        "Koruma aynı anahtar ve fiziksel diziyi gerektirir. Aday eksikleri seçici hatası sayılmaz.",
        "Geliştirme denetimi. Eğitim, kalibrasyon, etiket değişikliği, üretim güncellemesi ve kapalı TEST kullanımı yok.","",
        "[Üç erteleme](eksik_3.tsv) · [13 tür kararı](virgulsuz_13.tsv) · [21 kararın kanıtı](kanit_21.tsv) · "
        "[Bağlar](BAGLANTILAR.md) · [21 koşul](takdirde_21.tsv) · [18 tür karşılaştırması](tur_18.tsv) · "
        "[Adımlar](aday_izleri.tsv) · [Kontrol](kontrol_146.tsv) · [Dört ayrı kayıt](ayri_4.tsv) · "
        "[Panel](panel_515.tsv) · [Ölçümler](sonuclar.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
