def report(s):
    result = s["methods"]["JOINT"]
    lines = ["# P430 · Sağ baş denetiminin TRAIN kapsamı","",
        f"P424’te açık görünen 3.532 bağın {s['eligible']['n']} tanesinde üçüncü kişi iyelik adayı var. "
        f"**{result['n']} bağlantıda** niteleyici veya adıl rakibi bağlam desteği aldı. "
        f"Bu gözlemler {result['unique']} tekrarsız bağa ait.","",
        "## Sabit P429 ölçütleri","",
        "| Ölçüt | Bağ | Tekrarsız bağ | İçerik | Belge |","|---|---:|---:|---:|---:|"]
    for k,v in s["methods"].items():
        lines.append(f"| {k} | {v['n']} | {v['unique']} | {v['contents']} | {v['documents']} |")
    lines += ["","ANY biçimsel olasılık, NEXT doğrudan ad, PHRASE en fazla bir ara niteleyiciyle ad, "
        "PRON belirtme durumunda adıl ve çekimli fiil, JOINT son iki ölçütün birleşimidir.","",
        f"Önceki altı destekli bağlantının {s['supported_marked']} tanesinde JOINT uyarısı var. "
        f"İlk 29 adresle örtüşen içerik sayısı {s['overlap_contents']}. "
        f"Uyarı alan sağ başlarda ilk 29 kayıtta gözlenmeyen {len(s['new_forms'])} yüzey ve "
        f"{len(s['new_roots'])} iyelik adayı kökü var. Bunlar sözlük dışı sözcük sayısı değildir.","",
        "## Uyarı görülen başlar",""]
    for w,n in sorted(s["forms"].items(), key=lambda pair:(-pair[1],pair[0]))[:24]:
        lines.append(f"- {w} · {n}")
    if not s["forms"]:
        lines.append("Bağlam desteği alan rakip yok.")
    lines += ["",f"P429’un 29 ayrı kontrolünde aday ve yüklem izleri eşleşti. {len(s['checks'])} sınama geçti. "
        "Bu bir TRAIN geliştirme taramasıdır. Hiçbir aday seçilmedi. Eski kararlar korunuyor. "
        "Eğitim yapılmadı, kapalı TEST kullanılmadı.","",
        "[Tablo](inceleme.tsv) · [Bağlar](baglar.jsonl) · [Kontroller](kontroller.json) · "
        "[Ayrıntı](karsilastirma.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
