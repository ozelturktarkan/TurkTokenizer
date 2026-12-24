"""Render the audited results without changing the preregistered scoring rule."""
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent


def main():
    result = json.loads((BASE / "comparison.json").read_text(encoding="utf8"))
    a = result["aggregates"]
    labels = {"C0": "Yalnız metin", "C1": "Kök/ek bölümlemesi", "C2": "Ek işlevleri", "C3": "Cümle ilişkileri"}
    text = ["# P146 · Dört koşul, üç tohum, 128 eğitim adımı", "",
            "Önceden kaydedilmiş P145 protokolü 145, 146 ve 147 tohumlarıyla tamamlandı. "
            "12 adaptör, toplam 1.536 optimizer güncellemesi. Her adaptör aynı 224 eğitim sorusundan "
            "1.024 örnek sunumu gördü; aynı 112 geliştirme sorusunda ölçüldü. P21'in 166 kilitli dosyası korundu.", "",
            "**Kapsam:** Ajan üretimi sentetik geliştirme verisi; 40 bağlam, 6 sözcük/kişi ailesi. "
            "Eğitim ve geliştirmede ad/nesne aileleri ayrı, şablonlar ortak. Üç modelin aynı sorulara cevap vermesi "
            "336 bağımsız soru oluşturmaz. Genel Türkçe anlama veya bağımsız insan değerlendirmesi iddiası değildir.", "",
            "## Birincil sonuç", "",
            "Doğru yanıt sayısı / 112. Son checkpoint; hiçbir tohum veya ara checkpoint seçilmedi.", "",
            "| Koşul | Tohum 145 | Tohum 146 | Tohum 147 | Ortalama doğruluk |",
            "|---|---:|---:|---:|---:|"]
    for arm in labels:
        counts = a[arm]["exact"]["values"]
        text.append(f"| {arm} · {labels[arm]} | {counts[0]}/112 | {counts[1]}/112 | {counts[2]}/112 | %{a[arm]['accuracy_percent']['mean']:.2f} |")
    text += ["", "| Eşli fark | Ortalama yüzde puan | Üç tohumdaki aralık |", "|---|---:|---:|"]
    for contrast, record in result["contrasts"].items():
        d = record["difference_pp"]
        text.append(f"| {contrast} | {d['mean']:+.2f} | [{d['min']:+.2f}, {d['max']:+.2f}] |")
    text += ["", "Aralıklar tohumlar arasındaki min–maks değeridir; güven aralığı veya bağımsız genelleme belirsizliği değildir.", ""]
    if a["C0"]["exact"]["min"] == 112:
        text += ["**Yalnız metin bütün tohumlarda tavana ulaştı.** Bu kümede ek işlevi/cümle ilişkilerinin "
                 "daha yüksek doğruluk sağlamasına yer yoktur. Diğer koşulların eşit puanı ek katkı kanıtı sayılmaz; "
                 "düşük puanı varsa yalnız bu gösterim ve eğitim bütçesindeki farkı belirtir.", ""]
    else:
        text += ["Yorum, tek bir tohumdan değil yukarıdaki bütün eşli farklardan yapılmalıdır. "
                 "Aynı şablonların paylaşılması ve altı geliştirme ailesi, geniş genelleme iddiasını sınırlar.", ""]
    text += ["## Soru türleri", "", "Her hücre üç tohumdaki doğru sayısıdır. Paydalar her tohum için aynıdır.", "",
             "| Koşul | Sahip /40 | Veren /32 | Alıcı /32 | Olay /8 | Belirsiz sahip /8 | Sahip yok /8 |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for arm in labels:
        keys = ("owner_exact", "giver_exact", "recipient_exact", "event_exact", "ambiguous_owner_exact", "unstated_owner_exact")
        text.append("| " + arm + " | " + " | ".join(" / ".join(str(v) for v in a[arm][k]["values"]) for k in keys) + " |")
    text += ["", "| Koşul | Tüm soruları doğru bağlam /40 | Tüm soruları doğru aile /6 | Alıcıyı sahip söyleme | Kesilen yanıt |",
             "|---|---:|---:|---:|---:|"]
    for arm in labels:
        keys = ("all_correct_contexts", "all_correct_families", "owner_as_recipient_errors", "truncated")
        text.append("| " + arm + " | " + " | ".join(" / ".join(str(v) for v in a[arm][k]["values"]) for k in keys) + " |")
    text += ["", "## Ek bilginin kullanımı", "",
             "Aşağıdaki kontroller aynı eğitilmiş adaptör üzerinde yapılır. Yeni eğitim değildir. "
             "Kayıtların kaldırılması veya değiştirilmesi dağılım değişimi de yaratır; tek başına nedensellik ispatı değildir.", "",
             "| Koşul | Normal doğru /112 | Kanıt yok /112 | Başka bağlamın kanıtı /112 |",
             "|---|---:|---:|---:|"]
    for arm in ("C1", "C2", "C3"):
        text.append("| " + arm + " | " + " | ".join(" / ".join(str(v) for v in a[arm][k]["values"])
                    for k in ("exact", "removed_exact", "shuffled_exact")) + " |")
    text += ["", "Karıştırma sahiplik sorularının 40/40'ında farklı sahiplik cevabı taşır. "
             "Alıcı sorularının 28/32'sinde ve veren sorularının 24/32'sinde aynı cevap korunur. "
             "Bu nedenle toplam karıştırma puanından tek başına kanıta bağımlılık sonucu çıkarılmaz.", "",
             "| Koşul | Farklı sahiplik kaydıyla doğru /40 (145 /146 /147) |", "|---|---:|"]
    for arm in ("C1", "C2", "C3"):
        values = [r["shuffled_exact_on_changed"] for r in result["shuffle_audit"][arm] if r["field"] == "owner"]
        text.append(f"| {arm} | " + " / ".join(str(v) for v in values) + " |")
    text += ["", "Sembolik P143 çözümleyicisi bu dar geliştirme kümesindeki 112 alanın tamamını zaten doğru çıkarır. "
             "Dolayısıyla C3'ün bu kümedeki kazanımı olsa bile bunun kayıt okuma/sistemi kullanma mı, "
             "yeni muhakeme mi olduğu ayrılmalıdır.", "",
             "## Kaynak maliyeti", "",
             "| Koşul | Ort. istem tokenı | Ort. 128 adım eğitim süresi | Tepe eğitim belleği (en yüksek) |",
             "|---|---:|---:|---:|"]
    for arm in labels:
        text.append(f"| {arm} | {a[arm]['mean_input_tokens']['mean']:.1f} | {a[arm]['training_seconds']['mean']:.1f} sn | {a[arm]['peak_allocated_GiB']['max']:.3f} GiB |")
    text += ["", "Eğitim süreleri yükleme, veri hazırlama, dosya kaydı ve yanıt üreterek değerlendirmeyi içermez. "
             "Bellek PyTorch'un ayırdığı tepe eğitim belleğidir. Her kolun 128 adımı aynı padding dahil "
             "524.288 konumu işler; etkin token sayısı farklıdır. Aynı tensör boyutu tam eşit FLOP veya çıkarım maliyeti değildir.", "",
             f"Üç tohum ve bütün kontrollerin toplam duvar süresi: **{result['execution']['wall_seconds']/60:.1f} dakika**.", "",
             "## Denetim ve sınırlar", "",
             "- P21, model checkpoint'i, BPE ve P145 eğitim/özellik kaynaklarının özetleri korundu.",
             "- Her tohumda dört adaptör aynı başlangıç özetine, örnek sırasına ve yanıt tokenı bütçesine sahip.",
             "- 12 kaydın tamamında 128 sonlu kayıp/gradient adımı doğrulandı; 182.492.928 ana parametre donuk kaldı.",
             "- Eğitim öncesi modelin yanıtları her koşul için üç tohumda bire bir aynı.",
             "- Birincil ölçüm sabit exact-match. Eşanlamlı doğru yanıtları kaçırabilir; ham yanıtlar ve hatalar korunur.",
             "- Mevcut 84 metin ve eski kapalı TEST açılmadı/değiştirilmedi. P145'in eski sonuçları korunur.", "",
             "[Makinece okunur karşılaştırma](comparison.json) · [Tablo](comparison.csv) · [Yanlış yanıtlar](errors.csv) · "
             "[Ön kayıt](preregister.json) · [Yürütme kaydı](execution-summary.json)"]
    with (BASE / "SONUC.md").open("x", encoding="utf8") as f:
        f.write("\n".join(text) + "\n")
    print(BASE / "SONUC.md")


if __name__ == "__main__":
    main()
