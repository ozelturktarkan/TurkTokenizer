def render(result):
    c = result["counts"]
    passed = "karşıladı" if result["success"] else "karşılamadı"
    lines = ["# P213 · Eylemi yapan kişi ve soyad yolu", "",
             f"Pilot önceden belirlenen hedefi {passed}. Yerel özne bağıyla {c.get('new_correct_path',0)} "
             f"yeni doğru fiziksel yol seçildi. Yeni yanlış yol sayısı {c.get('new_wrong_path',0)}.", "",
             "| Kol | Doğru özel ad / 105 | Çekimser özel ad | Tek doğru fiziksel özel ad yolu | Sahte özel ad / 208 |",
             "|---|---:|---:|---:|---:|"]
    for arm, label in (("P212","P212"), ("window","Sağda eylem yakınlığı"), ("attachment","Yerel özne bağı")):
        m = result["totals"][arm]
        lines.append(f"| {label} | {m.get('PROPN/PROPN',0)} | {m.get('PROPN/abstain',0)} | "
                     f"{m.get('one_physical_proper_correct',0)} | {m.get('NOUN/PROPN',0)} |")
    lines.extend(["", "| Gerçek TRAIN bağlamı | Yakınlık kolu | Özne kolu | Gerekçe | Seçilen ID dizisi |",
                  "|---|---|---|---|---|"])
    for x in result["focus"]:
        ids = [str(n) for values in x["ids"].values() for path in values for n in path]
        lines.append(f"| {x['name']} ({x['sentence']}) | {x['window']} | {x['after']} | "
                     f"{x['reason']} | {', '.join(ids) or '—'} |")
    b = result["branches"]
    lines += ["", "| Yerel yapı | Biçimi karşılayan konum | Yeni doğru fiziksel yol |",
              "|---|---:|---:|"]
    for key, label in (("genitive_relative","Tamlayan + iyelikli fiilimsi + isim"),
                       ("finite_subject","Yalın özne + çekimli eylem")):
        lines.append(f"| {label} | {b.get(key+'/cue',0)} | {b.get(key+'/gain',0)} |")
    lines += ["", f"P212’nin 12 tek doğru fiziksel yolundan {c.get('prior_preserved',0)} tanesi korundu. "
              f"Cins isim kararları {c.get('common_preserved',0)}/208, eylemi hedefe bağlamaması gereken "
              f"dört kontrol {c.get('role_controls_preserved',0)}/4. P212'de çekimserlik dışında karar taşıyan "
              f"{c.get('active_preserved',0)}/{c.get('active',0)} konum aynı.", "",
              "Yakınlık kolu aynı ad adaylarıyla sekiz sağ komşuda eylem arar ve uyumlu soyad okumalarını açık bırakır. "
              "Özne kolu tek fiziksel yol ister. Bu nedenle tür desteği ile tek doğru ID dizisi ayrı sütunlardadır. "
              "Eylemi kimin yaptığına ilişkin elle incelenen karşılaştırma beş odak kaydıyla sınırlıdır. "
              "Diğer satırlarda doğruluk, kaynak kök ve ek yoluyla eşleşmeyi gösterir. Panel daha önce incelenmiş TRAIN verisidir."]
    return "\n".join(lines) + "\n"
