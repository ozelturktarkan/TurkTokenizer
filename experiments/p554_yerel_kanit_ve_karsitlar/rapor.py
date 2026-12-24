"""P554 · Son seçimden kazanım, ilk seçimden koruma ve karşıtlar ayrı gösterilir."""
from experiments.p543_kontrollu_a3.dosya import atomic
from .hazirla import table
from .bag import path


def typ(k):
    return {"NOUN":"ad","ADJ":"sıfat-fiil"}.get(path(k).end,path(k).end) if k else "—"


def mark(ok):
    return "korundu" if ok else "korunmadı"


def addresses(items):
    return ", ".join(items) or "yok"


def notes(out,rows,probes):
    body=["# P554 · Bağ ve karar kayıtları","",
          "Gösterilen kök ve yol sayıları yeni tür denetiminde kullanılan adaylara aittir. "
          "P553’te bulunan yüklem ve iç eylem için yeni bir çözümleme seçilmedi."]
    for w in rows:
        body+=["",f"## {w['phrase']} · {w['address']}","",w["context"],"",
            f"- İlk tercih {typ(w['first'])}, yeni seçim {typ(w['selected'])}, kaynak {typ(w['gold'])}.",
            f"- Yerel eylem “{w['local'] or '—'}”, dış yüklem “{w['predicate'] or '—'}”.",
            f"- Yeni koşul · {w['rule'] or 'yok'}. {w['reason']}."]
        if w["retry"]:
            body.append(f"- Eski yanlıştan P553 {typ(w['prior_retry'])}, P554 {typ(w['retry'])}.")
        if w["group"]=="hedef":
            body+= [f"- Kökler · {w['roots'] or '—'}. Doğrudan çekim yolu {w['direct']}, "
                f"belirtili iç eylem yolu {w['objects']}.",
                f"- Adayı bulunmayan bağlam sözcükleri · {w['unavailable'] or 'yok'}."]
    body+=["","## Ayrı karşıtlar","",
           "TRAIN satırında kaynak türü doğrulandı. Diğer satırlarda ölçülen davranış sıfat-fiil girişinin korunması. "
           "Kanıt çıkarımında cümle yazımı aynı kalır, belirtilen adaylar yalnız deneme kopyasından çıkarılır."]
    for w in probes:
        body+=["",f"### {w['code']} · {w['group']} · {w['edit']}","",w["context"],"",
            f"- Sıfat-fiil girişinden P553 {typ(w['prior'])}, P554 {typ(w['selected'])}.",
            f"- Ad girişinden P553 {typ(w['prior_noun'])}, P554 {typ(w['selected_noun'])}.",
            f"- {w['reason']}. Yeni geçiş · {w['rule'] or 'yok'}."]
    atomic(out/"BAGLANTILAR.md","\n".join(body)+"\n")


def report(result,out):
    rows=table(out/"kanit_21.tsv")
    probes=table(out/"karsit_9.tsv")
    notes(out,rows,probes)
    f=result["focus"]
    x=f["decisions"]
    all_=f["all"]
    c=result["controls"]["all"]
    pv=result["panel"]
    t=f["types"]
    lines=["# P554 · İki tür kararı ve karşıt örnekler","",
      f"İki hedeften {x['target_hits']}/2 geri alındı. Önceki 15 kazanımdan {x['saved']}/15 korundu. "
      f"Eski yanlışlardan toplam {t['retry_recovered']}/18 düzeldi. İlk doğru seçimler {x['first_kept']}/18.",
      f"Kontrol {c['exact']}/142. İki başlangıçta ortak panel koruması {pv['both_exact']}/489. "
      f"Eksiltili soruda erteleme {mark(x['ellipsis_held'])}.",
      f"Yeni kuralla sıfat-fiilden ada geçen karşıtlar · {addresses(x['new_probe_switches'])}.","",
      "## İki hedef ve ayrı eksilti","",
      "| Öbek | Yerel eylem | Yüklem | P553 | P554 | Kaynak | Karar gerekçesi |",
      "|---|---|---|---|---|---|---|"]
    for w in rows:
        if w["group"] in ("hedef","eksilti"):
            lines.append(f"| {w['phrase']} | {w['local'] or '—'} | {w['predicate'] or '—'} | "
                f"{typ(w['prior_retry'])} | {typ(w['retry'])} | {typ(w['gold'])} | {w['reason']} |")
    lines+=["","Tablodaki P553 ve P554 seçimleri P547’nin eski yanlış yolundan başlar. "
        "Eksiltili soru iki hedefe katılmaz. Bu satırda açık yüklem bulunmaması ve türün korunması ayrıca izlenir.",
        "- Yeni kazanım adresleri · "+addresses(x["gained"]),
        "- Önceki kazanımlardan kayıplar · "+addresses(x["lost"]),
        "- Eski yanlıştan hâlâ açık adresler · "+addresses(x["unresolved"]),"",
        f"P553 ile aynı kalan bağ izleri {x['same_trace']}/21. Yerel konum ve kaynak yolu {all_['local_paths']}/21, "
        f"çekimli yüklem ve kaynak yolu {all_['outer_paths']}/20. "
        "Bağlar ajan taslağıdır. Kaynak çekiminin adaylar arasında bulunması tek bir yol seçildiği anlamına gelmez.","",
        "## Karşıt örnekler","",
        "| Grup | Sıfat-fiil koruması |","|---|---:|"]
    for label,q in x["probes"].items():
        lines.append(f"| {label} | {q['kept']}/{q['n']} |")
    lines+=["","- Sıfat-fiil girişinde ada geçen tüm karşıtlar · "+addresses(x["probe_switches"]),
        "- P553’e göre en az bir başlangıçta farklılaşan karşıtlar · "+addresses(x["probe_changes"]),
        "","Doğal karşıt “seçmediğim takdirde” kaynakta sıfat-fiil. Dört tasarım ile dört kanıt çıkarımı "
        "davranış denetimidir. Sonuçları doğal eşleşmelere katılmadı.","","## Koruma","",
        f"“İstedikleri” sıfat-fiili {mark(x['protected_adj'])}. P553 ile karşılaştırmada "
        f"{c['gain']} kazanım, {c['loss']} kayıp, toplam {c['after']}/146 kontrol eşleşmesi var. "
        f"Dört önceki açık kayıtta {result['controls']['separate']['after']}/4 eşleşme var.","",
        "| Küme | P553 ile eşleşen | Korunan | Sıfat-fiil alt kümesinde korunan |","|---|---:|---:|---:|"]
    panel=table(out/"panel_515.tsv")
    for g in ("TRAIN","DEV","P225"):
        q=x["adj"][g]
        b,h=(c["before"],c["exact"]) if g=="TRAIN" else (pv[g]["before"],sum(v["preserved"]==v["cold_preserved"]=="True" for v in panel if v["panel"]==g))
        lines.append(f"| {g} | {b} | {h} | {q['kept']}/{q['n']} |")
    lines+=["","Sıfat-fiiller bu kümelerin içindedir. Panelde koruma aynı anahtar ve fiziksel diziyi gerektirir. "
        f"515 konumun {pv['scope_count']} tanesinde koşul dalı çalıştı. "
        f"Önceki seçimden {pv['all']['exact']}/489, baştan kurunca {pv['all']['cold_exact']}/489 korundu. "
        "Doğru adayın bulunmadığı 15 konum ayrı tutuldu.","",
        "18 eski kaybın tamamı kaynakta ad olan geliştirme kayıtlarıdır. Bu koşu bağımsız bir başarı ölçümü değildir. "
        "Eğitim, A2 kalibrasyonu, etiket değişikliği ve kapalı TEST kullanımı yok.","",
        "[İki hedef](hedef_2.tsv) · [Eksilti](eksilti_1.tsv) · [15 koruma](koruma_15.tsv) · [9 karşıt](karsit_9.tsv) · "
        "[Sıfat-fiiller](sifat_fiil_110.tsv) · [Bağlantılar](BAGLANTILAR.md) · [21 kanıt](kanit_21.tsv) · "
        "[18 yol](tur_18.tsv) · [Kontrol](kontrol_146.tsv) · [Panel](panel_515.tsv) · [Sonuç](sonuclar.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
