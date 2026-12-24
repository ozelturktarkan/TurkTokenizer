"""Koşu raporları. Yeni kapsam ve eski kontroller ayrı paydalardadır."""
from experiments.p543_kontrollu_a3.dosya import atomic
from .hazirla import table
from .bag import FORMS

LABEL={"base":"P555","only":"Yalnız kişi","combined":"Birlikte"}

def address_list(values):
    return ", ".join(values) or "yok"


def detail(out):
    entries=table(out/"gecisler.tsv")
    opposite=table(out/"karsit_tur.tsv")
    lines=["# P556 · Kişi, tür ve yüklem bağları","",
        "Bu listede adresler aynı çekimi paylaşan ad ve sıfat-fiil çifti içinde, kaynak yolu bulunan konumlardır. "
        "Aynı kayıt, yazım ayrıntısında ve toplamda görünebilir.","",
        "## Aynı kişide karşıt kaynak türleri",""]
    found=False
    for r in opposite:
        if r["mixed"]!="True" or r["cohort"]=="tümü":
            continue
        found=True
        lines.extend([f"### {r['cohort']} · {r['spelling']} · {r['person']}","",
             f"- Ad ({r['noun']}) · {r['noun_addresses']}",f"- Sıfat-fiil ({r['adj']}) · {r['adj_addresses']}",""])
    if not found:
        lines+=["Ayrı gruplarda iki türü de gösteren kişi bulunmadı. Seyrek gruplarda tek tür görülmesi kural kurmak için yeterli olmaz.",""]
    lines+=["## Önceki 22 doğal konum ve diğer eş çiftler","",
            "| Küme | Konum | Öbek | Kişi | Kaynak | Sınır | Yerel | Yüklem | Yüklemde kişi |",
            "|---|---|---|---|---|---|---|---|---|"]
    for w in entries:
        if w["status"]!="eş çift":
            continue
        lines.append(f"| {w['cohort']} | {w['address']} | {w['raw']} {w['spelling']} | {w['source_person']} | "
            f"{w['source_type']} | {w['edge']} | {w['local'] or '—'} | {w['outer'] or '—'} | "
            f"{w['predicate_person'] or '—'} |")
    lines+=["","Adayın bağlandığı konumdaki morfolojik yolun kaynakta bulunması, sözdizimsel bağı tek başına doğrulamaz."]
    atomic(out/"BAGLANTILAR.md","\n".join(lines)+"\n")


def report(result,out):
    detail(out)
    s=result["sweep"]
    p=result["protection"]
    f=result["focus"]
    pv=result["panel"]
    lines=["# P556 · Üç koşul yapısında iyelik, öbek sınırı ve yüklem","",
        f"{s['sentences']} TRAIN cümlesinde {s['hits']} yüzey geçişi. Kaynak yolu eş çiftte olan "
        f"{s['matched']} konumun 22’si önceki grupta, {s['additional']} tanesi bu grubun dışında.",
        f"Birlikte değerlendirildiğinde önceki seçimler {s['preserved']}/22, geri kazanımlar {s['retained']}/17, "
        f"kontrol {p['control_kept']}/142, panel {p['panel_kept']}/489.","",
        "## Kapsam","",
        "| Yazım | Geçiş | Aday çifti var | Kaynak çiftte | 22 dışında | Diğer eylem adı veya gelecek | Kaynak adayı eksik |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for form in FORMS:
        v=s["forms"][form]
        lines.append(f"| {form} | {v['hits']} | {v['with_pair']} | {v['matched']} | {v['new']} | {v['other_action']} | {v['missing']} |")
    lines+=["","“Halinde” ve “hâlinde” aynı başlık altında iki yazımdır. Kaynakta eylem adı veya gelecek "
        "sıfat-fiili bulunanlar ayrıca gösterilir. Kapsam sütunları kesişebilir.","",
        "Birbirini dışlayan sayım grupları",""]
    for k,n in sorted(s["status"].items()):
        lines.append(f"- {k} · {n}")
    lines+=["","## İki yönde karşılaştırma","",
        "| Küme | Kol | Konum | Doğru giriş korundu | Doğru bozuldu | Yanlıştan düzeldi | Girişe bağlı kaldı |",
        "|---|---|---:|---:|---:|---:|---:|"]
    for w in s["comparison"]:
        lines.append(f"| {w['cohort']} | {LABEL[w['arm']]} | {w['n']} | {w['kept']} | {w['loss']} | {w['recovered']} | {w['deferred']} |")
    lines+=["","Her konum, kaynak çiftinin iki ucundan ayrı ayrı başlatıldı. Doğru başlangıç ve ters başlangıç aynı konumu kullanır. "
        "Kişi kolu, önceki 22 örneğin dağılımından çıkarılmış bir varsayımdır. Birlikte kolu P555’in ortak kararını korur. "
        "Ek oy için tek çift, doğrulanmış işaret, açık sınır ve yüklemde kişi uyumu gerekir. "
        "Kişi farkı tek başına hata sayılmaz.","",
        "22 dışındaki grupta hem ad hem sıfat-fiil kaynağı görülen iyelik kişileri · "+address_list(s["mixed"])+".",
        "","## Koruma ve bağ izi","",
        f"- P555’in 22 başlangıç seçimi yeniden kurulduğunda {s['baseline']}/22 uyum. Aynı bağ izi {s['same_links']}/22.",
        f"- Birlikte kolunda kaybedilen önceki seçimler · {address_list(s['changed'])}. "
        f"Kaybedilen geri kazanımlar · {address_list(s['restored_loss'])}.",
        f"- P555 karşılaştırmasında ilk seçim {f['types']['first_kept']}/18, eski yanıttan geri kazanım "
        f"{f['types']['retry_recovered']}/18. Önceki 21 bağda yerel eylem {f['all']['local_paths']}/21, "
        f"açık yüklem {f['all']['outer_paths']}/20. İki soru {f['decisions']['protected_questions']}/2.",
        f"- 146 kontrolün {p['control_scopes']} konumunda koşul dalı var. Kontrol kaybı · {address_list(s['control_loss'])}. "
        f"P555 tekrarında doğru sıfat-fiiller {f['decisions']['adj_kept']}/110 ve karşıtlar {f['decisions']['probes_kept']}/9.",
        f"- Panelde DEV {pv['DEV']['after']}/412, P225 web {pv['P225']['after']}/103. İki başlangıçta "
        f"{p['unchanged_panel']}/515 aynı anahtar ve ID dizisi, {p['panel_scopes']} etkin koşul konumu. "
        "Bu panel önceki seçimleri denetler.","",
        "Kaynak yolu uyumu, bir yüklem adayının gösterdiği konumdaki kayıtlı çözümlemenin adaylar arasında bulunmasıdır. "
        "Yeni bağlar için bağımsız sözdizimi referansı yok. Sonuçlar TRAIN ve geliştirme kontrollerine aittir. "
        "Eğitim, kalibrasyon, kapalı TEST ve üretim değişikliği yok.","",
        "[Bağlantılar](BAGLANTILAR.md) · [Tüm geçişler](gecisler.tsv) · [Çiftler](ciftler.tsv) · "
        "[Tüm kaynak türleri](kaynak_dagilimi.tsv) · [Eş çift dağılımı](dagilim.tsv) · [Karşıt türler](karsit_tur.tsv) · [Kollar](kollar.tsv) · "
        "[22 konum](koruma_22.tsv) · [17 önceki kazanım](koruma_17.tsv) · [Kontroller](kontrol_146.tsv) · "
        "[İki soru](soru_2.tsv) · [Panel](panel_515.tsv) · [Sonuç](sonuclar.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
