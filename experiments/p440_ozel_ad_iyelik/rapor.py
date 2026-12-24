"""Tam aday çiftlerinin koşullu korunması ve açık riskler."""
from collections import Counter
import json


def path_label(key):
    lemma,root,seq,final=json.loads(key)
    return " + ".join([lemma,root,*[k for k,_ in seq]]+([final] if root!=final else []))


def flag(x):
    return "ölçülemedi" if x is None else "var" if x else "yok"


def report(result):
    t=Counter(result["totals"])
    all_cases=Counter(result["overall"])
    first=result["focus"][0]
    stages={"alignment":"Sınır","incomplete":"Eksik arama","missing":"Beklenen aday eksik",
            "no_link":"Bağ kurulmadı","blocked":"Bağ kapalı","negative_risk":"Yanlış bağ riski",
            "negative_empty":"Çift kalmadı","filtered":"Beklenen çift elendi",
            "single":"Tek çift","multiple":"Rakip var"}
    groups={"matrix":"Zina ve Nadya","curly":"Kıvrımlı kesme","outer":"Belirtme hâli","transfer":"İzmir"}
    lines=["# P440 · Özel adlarda iyelik uyumu","",
           f"**Benim Zina’m** · Kaynakla aynı çift P439’da {flag(first['pre'])}, P440’ta {flag(first['post'])}. "
           f"Son durumda {len(first['after'])} çift var.",
           f"TRAIN’de {t['changed']} bağ değişti. Kaynakla aynı {t['recovered']} çift geri geldi. "
           f"{t['risk_links']} bağda kaynaktan farklı yeni çift var. Karşılaştırılamayan değişim sayısı {t['unscored_changes']}.",
           "", "[Beş kayıt](bes_bag.json) · [Tablo](inceleme.tsv) · [TRAIN](train.jsonl) · "
           "[Yeni örnekler](tasarim.jsonl) · [Önceki örnekler](onceki.jsonl) · "
           "[Sayaçlar](result.json) · [Makbuz](receipt.json)","",
           "## Beş TRAIN kaydı","",
           "Her iki sözcüğün kaynak anahtarı birlikte aranır. Son sütunlar bütün çiftlerin sayısını ve kaynakla aynı çiftin korunmasını gösterir.","",
           "| Tamlayan → baş | Kaynak baş | K04.2 | Çift sayısı | P439 | P440 |",
           "|---|---|---|---:|---|---|"]
    for r in result["focus"]:
        lines.append(f"| {' → '.join(r['raw'])} | {path_label(r['source'][1])} | {flag(r['active'])} | "
                     f"{len(r['base'])} → {len(r['after'])} | {flag(r['pre'])} | {flag(r['post'])} |")
    notes=["Açık birinci tekil kişi ve özel ad. Beklenen yol P21’de mevcut.",
           "Kısaltmanın üçüncü kişi iyeliği zaten P439 kapsamında.",
           "Aradaki sıfat korunuyor. Birden çok sol yol aynı özel ad başını destekleyebilir.",
           "Kaynak ortak ad yolunu taşıyor. Büyük harf özel ad seçimi için tek başına yeterli değil.",
           "Kaynak kökü soyad. Elde bulunan yollar soyadı köklü. Bu konum aday eksikliği grubunda."]
    for r,note in zip(result["focus"],notes):
        lines.extend(["",f"- “{r['context']}” · {note}"])
    lines.extend(["","## TRAIN kapsamı","",
        f"{t['all']} kayıtlı bağdan {t['live']} tanesi açık. K04.2 etkin olanların sayısı {t['active']}. "
        f"{t['present']} bağda iki kaynak anahtarı da mevcut. {t['gap']} bağda en az bir kaynak yolu eksik. "
        f"{t['outside']} bağ ayrıca karşılaştırılamadı.","",
        "| Ölçü | Sayı |","|---|---:|",
        f"| Kaynak çifti korundu | {t['base']} → {t['after']} |",
        f"| Daha önce korunan kaynak çifti kaybedildi | {t['lost']} |",
        f"| Değişen benzersiz içerik ve konum çifti | {t['unique_changed']} |",
        f"| Eklenen çiftler / kaynaktan farklı ek çiftler | {t['added']} / {t['extra_nonref']} |",
        f"| Değişen bağlarda birden çok çift kaldı | {t['changed_multiple']} |",
        f"| Tüm açık bağlarda birden fazla çift / hiç çift yok | {t['multiple']} / {t['empty']} |",
        f"| P439’da geri gelen 10 kaynak çifti korundu | {t['prior_ten']} |",
        f"| P419 RF’deki 22 eski baş anahtarı korundu | {t['prior_heads']} |","",
        "## Yeni tasarımlar","",
        "Olumlu örnekte hedeflenen zamir ve özel adın aynı çiftte kalması aranır. "
        "Uyumsuz örnekte adresteki herhangi bir çift risk sayılır. "
        "Aday eksikliği veya bölünmüş yazım, doğru ret sayılmaz.","",
        "| Grup | Olumlu | İki aday var | Korundu | Uyumsuz | İki aday var | Riskli adres | K04.2 etkin |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for k,label in groups.items():
        c=Counter(result["groups"][k])
        lines.append(f"| {label} | {c['positive']} | {c['positive_available']} | "
                     f"{c['positive_before']} → {c['positive_after']} | {c['negative']} | {c['negative_available']} | "
                     f"{c['negative_before']} → {c['negative_after']} | {c['active']} |")
    lines.extend(["",f"Olumlu örneklerde {all_cases['gained']} yeni koruma ve {all_cases['lost']} kayıp görüldü. "
                  f"Uyumsuz kontrollerde {all_cases['new_risk']} yeni riskli adres var. "
                  f"Tüm tasarımlarda beklenen çift dışında eklenen çift sayısı {all_cases['risk_pairs']}.","",
                  "| Kod | Öbek | Beklenti | K04.2 | P439 | P440 | Durum |","|---|---|---|---|---|---|---|"])
    for d in result["design"]:
        expected="uyumlu" if d["positive"] else "uyumsuz"
        lines.append(f"| {d['id']} | {d['text']} | {expected} | {flag(d['active'])} | "
                     f"{flag(d['base'])} | {flag(d['after'])} | {stages[d['stage']]} |")
    prior=result["prior"]
    lines.extend(["","## Sınırlar","",
        f"Önceki {prior['expectations']} beklentinin kayıtlı bağlantılarında {prior['changed_edges']} değişim. "
        "Önceden açık kalan riskler "+", ".join(prior["prior_risks"])+". "
        "Üç yazım kontrolü ve 52 aday eksikliği kontrolü ayrı tutuldu.","",
        f"{len(result['checks'])} yapay denetim geçti. Bir çifti korumak, o ilişkiyi bağımsız olarak doğrulamaz. "
        "Etiket, üretim seçimi, P21, eğitim ve kalibrasyon değişmedi. Kapalı TEST açılmadı.",""])
    return "\n".join(lines)
