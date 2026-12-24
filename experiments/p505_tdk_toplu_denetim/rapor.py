"""Koşu raporu."""
def report(result):
    t=result["totals"]
    net=result["network"]
    status="Kısmi TDK kapsamı" if t["pending"] else "TDK sorguları tamamlandı"
    lines=[
        "# P505 · Mevlevihane, Melami ve toplu sözlük denetimi","",
        f"**{status}.** Yerel denetim 416 çiftte 573 konumu kapsadı. TDK’de 409 yazımın "
        f"{t['answered']} tanesine yanıt alındı. {t['pending']} yazım bekliyor.",
        "",
        f"18 konumun {t['empty']} tanesinde eski aday kümesi boştu. Sınırlı isim taslağı "
        f"{t['matched']} kaynak dizisini içeriyor. {t['ambiguous']} konumda birden çok olasılık var. "
        "Bu sayılar seçici başarısını veya düzeltilmiş hata sayısını ölçmüyor.",""]
    if t["pending"]:
        if net["stop"]:
            lines+=[f"Sorgular durdu. Kaydedilen neden {net['stop']['reason']}. "
                    "Erişim veya hizmet sorunu giderildiğinde BASLAT.cmd ile eksik sorgulardan devam edilebilir.",""]
        else:
            lines+=["Yerel seçenek kullanıldı. BASLAT.cmd bekleyen TDK sorgularını tamamlar.",""]
    lines+=["## İki maddeyi neden ayırıyoruz?","",
        "TDK’de iki maddede de isim etiketi var. [Mevlevihane](https://sozluk.gov.tr/gts?ara=mevlevihane) "
        "için `ozel_mi=0`, [Melami](https://sozluk.gov.tr/gts?ara=melami) için `ozel_mi=1`. "
        "Özel ad ve sıfat rakiplerini koru. Her kök yalnız bir belgede görülüyor.","",
        "- “Galata Mevlevihanesi” öbeğinde baş iyelik eki taşıyabilir. “Mevlevihane Caddesi’nde” örneğinde aynı kök sokak adının sol ögesidir.",
        "- “Geriye kalan mevlevihaneleri keşfedebilirler” için kaynak çoğul ve iyelik taşıyor. Nesne bağlamı çoğul ve belirtme okumasını da destekliyor. Bu adresi kaynak incelemesinde tut.",
        "- “Onlar da Melamiydi” ek fiilli bir yüklem. Ek fiil, kökün türü konusunda tek başına karar vermiyor.","",
        " | Ajanın bağlam yorumu | Konum |","|---|---:|"]
    lines.extend(f"| {label} | {n} |" for label,n in result["groups"].items())
    lines+=["",f"18 ham yazımın {t['proper']} tanesinde P21 aynı kökte özel ad yolu verdi. "
        f"{t['quoted']} kesme denemesinin {t['quote_suffix']} tanesinde kök, ekler ve son tür uyuştu. "
        "Bunlar yazım önerisi değildir. "
        f"18 + 10 konumdaki {t['before']} eski seçimin {t['preserved']} tanesi ham adaylarda yeniden göründü. "
        f"Tüm yazımlarda araması eksik kalan benzersiz biçim sayısı {t['incomplete']}.","",
        f"On sıfat kontrolünde kaynakla tam uyum {t['control_match']}/10. İsim taslağı sıfat önermiyor. "
        "Kontroller karşılaştırma içindir.","",
        "[Odak](odak_18.tsv) · [Sıfatlar](sifat_10.tsv) · [Yazım denemeleri](yazimlar.tsv)","",
        "## Toplu sözlük denetimi","",
        f"Önbellekten {net['cached']}, bu çalıştırmada {net['added']} yanıt. Özel ad sütunu kaynak türünü, "
        "inceleme sütunu kaynakta veya sözlükte özel ad işareti bulunan çiftleri sayıyor. "
        "Tür desteği, yalnız birebir yazımlardaki açık tür etiketlerine dayanıyor.",""]
    for title,field in (("TDK kanıtı","states"),("P21 sözlük durumu","local"),("İnceleme konusu","review")):
        lines += [f"| {title} | Çift | Konum | Özel ad | Özel ad incelemesi | Çok belgeli çift |","|---|---:|---:|---:|---:|---:|"]
        lines.extend(f"| {label} | {n['pairs']} | {n['positions']} | {n['proper']} | {n['flagged']} | {n['multi_doc']} |"
                     for label,n in result[field].items())
        lines+=[""]
    lines+=["Önce birden çok belgede görülen, yazımı ve türü desteklenen çiftlerin kök sınırlarını incele. "
            "Sonuçsuz sorgular ve özel adlar için eksik sözlük kararı verme. "
            "34 önceki konum, 132 yol ve 78 kontrol ayrı tutuldu.","",
            "[416 çift](toplu_416.tsv) · [573 konum](konumlar_573.tsv) · [TDK kayıtları](tdk.json) · "
            "[Kontroller](kontroller.json) · [Sayımlar](result.json)","",
            f"{len(result['checks'])} yapay sınama. İç geliştirme ve ajan taslağı. P21, etiketler ve üretim sabit. "
            "Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.",""]
    return "\n".join(lines)
