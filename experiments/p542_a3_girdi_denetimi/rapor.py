"""Sadece ölçülen kapsamı raporla. Boş alan, görünmeyen veya ölçülmeyen bilgidir."""
def num(n):
    return f"{n:,}".replace(",",".")

def report(res,out):
    roles={z["role"]:z for z in res["roles"]}
    fit=roles["ranker_fit"]
    info=res["training_data"]
    data=info["natural"]
    ctrl=res["contract"]
    fields=ctrl["feature_candidates"]
    caption=" · ".join(fields) or "Bu koşuda aktarım adayı önerilmedi."
    blocks=" · ".join(ctrl["blocked"]) or "Yapısal engel kaydedilmedi."
    lines=["# P542 · A3 girdi ve eğitim verisi denetimi","",
        f"98 işaretten {len(fields)} tanesi kontrollü karşılaştırma adayı. {caption}",
        f"Yüzey farkı {num(res['direct_diff'])}, tam arama koşuluna bağlı altı işarette fark {num(res['conditional_diff'])}.",
        f"İç A3 öğrenme rolünde ortak ölçüm alanıyla hizalanan {num(fit['aligned'])} örnek ve {num(fit['aligned_rows'])} aday satırı var.",
        blocks,"","Eğitim veya kalibrasyon başlatılmadı. Bu koşu yeni model başarımını ölçmedi.","",
        "## Hedef konumda hesaplanabilen işaretler","",
        "| İşaret | Durum | P501 | Gözlenen | Fark | A3 öğrenme örneği | Aday türü veya ek dizisi farklı |",
        "|---|---|---:|---:|---:|---:|---:|"]
    for z in res["inventory"]:
        if z["level"] in ("B","A"):
            label=z["label"].lstrip("'")
            lines.append(f"| {label} | {z['transfer']} | {num(z['reference'])} | {num(z['visible'])} | "
                         f"{num(z['difference'])} | {num(z['fit_examples'])} | {num(z['fit_varied'])} |")
    lines.extend(["","Üç yüzey işareti doğrudan okunur. Altı aday işareti yalnız görülen anahtarlardan hesaplandı. "
        "Tam arama bayrağı çağrıya gelmediğinden bu altı işaret ilk öneriye girmez. Son sütun adaylarla etkileşim fırsatını sayar. "
        "Aynı örnekte birden çok işaret bulunabilir. Öğrenme kazancı için karşılaştırma gerekir.","",
        "Üç karşıt çift işareti komşu adaylarına ve aralığa bağlı. 44 bağ ve 42 anlam işaretinin mevcut tanımları için "
        "doğrudan doğrulanmış bir A3 hesabı yok. Bu satırlarda ölçülmeyen alanlar boş bırakıldı.","",
        "## P21 eğitim dosyaları ve roller","",
        "| Rol | Belge | Cümle | Uygun | Kaynak adayda | Aday eksiği | Puan dışı | Eski örnek | Hizalı | Aday satırı (hizalı) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for name,z in roles.items():
        lines.append("| "+name+" | "+" | ".join(num(z[f]) for f in
            ("documents","sentences","eligible","present","gap","outside","examples","aligned","aligned_rows"))+" |")
    lines.extend(["","Hizalı sütunu P21 örneğini ve P501 uygunluğunu birlikte arar. Yalnız ranker_fit rolü A3 iç öğrenme havuzudur. "
        "fit A2 için, threshold eşik için, assessment daha önce görülmüş iç değerlendirme için ayrılmıştır. excluded öğrenmeye girmez.","",
        f"P21 matrisinde {num(data['examples'])} örnek, {num(data['rows'])} aday satırı var. "
        f"Yeniden hesaplanan özelliklerde {num(data['row_differences'])} satır farkı, kanonik sırada "
        f"{num(data['order_differences'])} örnek farkı bulundu. 86 tek çekirdekli örnek ayrı kayıtlı.",
        f"Kaynak konum sırasıyla matris sırası {num(data['reordered_sentences'])} cümlede farklı. "
        "Örnekler cümle ve konumla eşlendi. P21 satır sırası korundu. İlk koşunun doğrulanmış A3 izleri kullanıldı.",
        f"P17 yardımcı grubunda {num(info['auxiliary']['examples'])} örnek, "
        f"{info['auxiliary']['label_differences']} hedef sırası farkı ve {len(info['authored_hits'])} iç değerlendirme içerik kesişimi var. "
        "Ana ve yardımcı eğitim tabloları birleştirilmedi.","",
        "## P541 kararlarıyla ortak adresler","",
        "| Kontrol | Adres | A3 öğrenme rolünde | Yüzey işareti | Koşullu işaret |",
        "|---|---:|---:|---:|---:|"])
    for name in dict.fromkeys(v["panel"] for v in res["panels"]):
        part=[v for v in res["panels"] if v["panel"]==name]
        total=lambda k:num(sum(v[k] for v in part))
        inner=next(v for v in part if v["role"]=="ranker_fit")
        lines.append(f"| {name} | {total('positions')} | {num(inner['positions'])} | {total('surface')} | {total('conditional')} |")
    lines.extend(["","Paneller örtüşür. lost grubunda eski seçicinin eşleştirdiği 83 yolu kural kaçırdı. "
        "gain grubunda kural 17 uyuşmazlığı düzeltti. Bu işaretlerin bulunması yeni bir seçicinin sonucu değiştireceğini göstermez. "
        "Kontrol adresleri ve önceki kararlar özellik olarak verilmedi.","",
        "## Sonraki karar","",
        "Engel varsa önce ilgili girdi farkını incele. Engel yoksa doğrudan işaretleri adayın türü ve olay dizisiyle birlikte, "
        "aynı örnekler ve ayarlarla temel seçiciye karşı sınamak için bir deney tasarlanabilir. Her A3 için kendine bağlı bir A2 gerekir. "
        "Görülmüş iç veriler bağımsız ölçüm sayılmaz. P21 ve BPE değişmedi.","","## Kayıtlar",""])
    for filename in ("aktarim_98.tsv","isaret_rol.tsv","roller.tsv","ortusme.tsv","kontrol_gruplari.tsv",
                     "risk_908.tsv","ayrik_ornekler.tsv","matris.json","sozlesme.json","result.json","receipt.json"):
        lines.append(f"- [{filename}]({filename})")
    return "\n".join(lines)+"\n"
