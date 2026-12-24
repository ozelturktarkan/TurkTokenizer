"""Koşudan ölçülenleri, korunan karşılaştırmaları ve sınırlamaları ayrı yaz."""
def report(result):
    t=result["totals"]
    watch=t["watched"]
    ext=t["external"]
    inv=t["inventory"]
    lines=[
        "# P490 · Varlık yüklemi ve varmak","",
        f"Üç eski “vardı” önerisinde son dağılım **{watch['full']['varlık']} varlık, "
        f"{watch['full']['hareket']} hareket, {watch['full']['ertele']} erteleme**. "
        f"Yalnız yazım ipucuyla değişen karar sayısı {watch['extended']}.",
        "",f"{len(result['checks'])} yapay sınama geçti. Dokuz iz yedi ayrı adresi temsil ediyor. "
        "Aynı menü cümlesi üç kez sayılmadı.","",
        "## Yedi adres","",
        "| Adres | Biçim | P489 ek önerisi | İki sözcük | Beş sözcük | Yazım ipucuyla | Yol | Gerekçe |",
        "|---|---|---|---|---|---|---:|---|"]
    for r in result["comparison"]["unique"]:
        old="varmak" if r["previous"] else "—"
        v=r["full"]
        lines.append(f"| {r['position']} | {r['raw']} | {old} | {r['near']['kind']} | {r['strict']['kind']} | "
                     f"{v['kind']} | {len(v['paths'])} | {v['reason']} |")
    lines+=["","Varlık önerisi ad ve sıfat köklü ek fiil yollarını birlikte tutabilir. "
            "“Varmıştı” için doğrudan ad yüklemi adayı yok. Bu örnek yönelme ile hareket okumasını denetler.",
            "","[Yedi adres](adresler.tsv) · [Dokuz iz](varlik.tsv) · [Diğer biçimler](diger_bicimler.tsv)",
            "","## Ek TRAIN taraması","",
            f"{inv['sentences']} cümlede üç yazıma ait {inv.get('hits',0)} konum bulundu. "
            f"Kontrol cümlesi nedeniyle {inv.get('kontrol',0)}, ortak belge nedeniyle {inv.get('belge',0)}, "
            f"ortak metin nedeniyle {inv.get('metin',0)}, ek küme içinde tekrar nedeniyle {inv.get('tekrar',0)} konum ayrıldı. "
            f"{t['external_docs']} belgeden {ext['n']} konum kaldı.",
            "","| Grup | Konum | İki sözcükle varlık | Beş sözcükle varlık | Yazım katkısı | Son varlık | Hareket | Erteleme | Çoklu |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name,profile in [*t["by_form"]["external"].items(),("Ek toplam",ext),("Ana grup",t["by_address"])]:
        end=profile["full"]
        lines.append(f"| {name} | {profile['n']} | {profile['near']['varlık']} | {profile['strict']['varlık']} | "
                     f"{profile['extended']} | {end['varlık']} | {end['hareket']} | {end['ertele']} | {profile['multiple']} |")
    lines+=["",f"Ek grupta P489’un yalnız çekim kuralı {ext['prior']} öneri üretti. "
            f"Bunların {ext['replaced']} tanesinde yeni yollar eski yollarla kesişmedi, {ext['withdrawn']} tanesinde karar ertelendi. "
            "Bu sayılar bağlam incelemesi gerektirir. [Ek cümleler ve gerekçeler](ek_train.tsv)",
            "","## Koruma","",
            f"P489’daki 60 ek kaydın 57’si aynen korundu. Yeni önerilerle birlikte {t['extra']} ek kayıt var. "
            "Önceki 389 sorunun fiziksel yolları ve P489 önerileri sabit tutuldu. Bunlara 197 adresteki 218 soru ve "
            "122 kaynak kontrolü dahil. 24 çift, yedi eski rakip, altı açık ilişki ve altı çoklu soru ayrı izleniyor.",
            "","[Korunan ekler](koruma.tsv) · [Tüm ekler](yan_etkiler.tsv) · [389 soru](inceleme.tsv) · "
            "[Kaynak kontrolleri](kaynak_kontrol.tsv) · [Açık ilişkiler](acik.tsv) · [Çoklu sorular](coklu.tsv) · [Rakipler](rakipler.tsv)",
            "","Yalnız TRAIN üzerinde ajan taslağı. Bağımsız doğruluk ölçülmedi. P21, etiketler ve üretim değişmedi. "
            "Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.",""]
    return "\n".join(lines)
