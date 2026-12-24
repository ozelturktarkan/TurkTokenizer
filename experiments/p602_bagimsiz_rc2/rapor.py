"""Tam eşleşme ile sayısal eşitliği ayıran yerel kurulum raporu."""
from .hazirla import ARCHIVE, WHEEL, RELEASE


def n(i):
    return f"{i:,}".replace(",", ".")


def report(result):
    comp = result["comparison"]
    t = comp["totals"]
    ok = comp["exact"]
    install = result["install"]
    lines = [
        f"# P602 · TürkTokenizer P601 · {RELEASE}", "",
        "**Temiz kurulum ve P601 karşılaştırması geçti.**" if ok else
        "**P601 ile fark bulundu. Yayın adayını bekletin.**", "",
        "| Denetim | Eşleşen | Beklenen |", "|---|---:|---:|",
        f"| Tüm karar alanları aynı cümle | {n(t['matched'])} | {n(t['sentences'])} |",
        f"| Aralığı, seçimi ve dizisi aynı konum | {n(t['same_positions'])} | {n(t['positions'])} |",
        f"| Cümlede aynı sıradaki token kimliği | {n(t['same_tokens'])} | {n(t['expected_tokens'])} |",
        f"| Kaynak aralığına hizalanamayan kabul | {t['same_unaligned']} | 2 |", "",
        f"Kurulu motor {n(t['tokens'])} token üretti. DEV’de {n(t['DEV'])} cümle ve {n(t['DEV_positions'])} konum, "
        f"P225’te {n(t['P225'])} cümle ve {n(t['P225_positions'])} konum denetlendi. "
        f"51 partide aynı arşivden doğrulanarak yeniden kullanılan cümle sayısı {t['reused']}.", "",
        "## Temiz kurulum", "",
        f"Windows x64, CPython {install['python']}, NumPy 1.26.4 ve SciPy 1.14.1. "
        f"Çevrimdışı kurulum, pip check, CLI sürümü, CLI ve API eşitliği ile {install['smoke']} API kontrolü geçti. "
        f"166 kilitli P21 dosyası dahil {result['files']} çekirdek dosyası doğrulandı. "
        "İzole Python istemcisinde proje dosyası okuması, proje modülü veya ağ bağlantısı saptanmadı.", "",
        "## P601 adreslerinin korunması", "",
        "| P601 grubu | Aynı karar | Hedef |", "|---|---:|---:|"]
    for name,label in (("original","P571 doğru kabul"),("gains","Kazanım"),("correct","Doğru kabul"),
                       ("original_token","P571 doğru tekil dizi"),("token","Doğru tekil dizi"),
                       ("token_gains","Yeni doğru tekil dizi"),("same_ids","Dizi sabitken düzelen"),
                       ("prior4","Çoklu yol kazanımı"),("blocks","Engelleme"),
                       ("history","Tarihsel karar"),("remaining","Kalan yanlış kabul")):
        v=comp["guards"][name]
        lines.append(f"| {label} | {n(v['matched'])} | {n(v['expected'])} |")
    lines.extend(["",
        "P601’in 22.259/22.409 doğru kabul ve 21.680/21.781 doğru tekil dizi sonucu korundu. "
        "P601’deki 150 yanlış kabul de aynen kaldı." if ok else
        f"{len(comp['differences'])} cümlede fark var. Önceki toplamlar yeni paket için doğrulanmadı. "
        "Konumlarda fark görünmese bile aday, puan veya ara kararlarda fark olabilir.",
        "", "Kaynak etiketleri yeniden puanlanmadı. Tablodaki gruplar örtüşebilir. "
        "DEV ve P225 geliştirme verileridir. Bu denetim yeni metinlerdeki doğruluğu ölçmez. "
        "Eğitim, kalibrasyon, kapalı TEST, kararlı sürüm değişikliği veya yayın yapılmadı.",
        "", "## Yerel çıktılar", "",
        f"* [Çevrimdışı ZIP]({ARCHIVE}) ve [SHA-256]({ARCHIVE}.sha256)",
        f"* [Python wheel]({WHEEL})",
        f"* ZIP SHA-256 `{result['zip_sha256']}`",
        "* [İçerik](paket.json) · [Kurulum](kurulum.json) · [Karşılaştırma](karsilastirma.json)",
        "* [Konumlar](konumlar.tsv.gz) · [Konum farkları](farklar.tsv) · [Makbuz](receipt.json)",
        "", "Yalnız ZIP ve yanında verilen özet dosyası dağıtım için adaydır. "
        "Karşılaştırma kayıtlarını ve günlükleri yerel tutun.", ""])
    return "\n".join(lines)
