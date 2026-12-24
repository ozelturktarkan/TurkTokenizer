# P313 · Olay Görüntüleyicisi ve Kapanma Olayı Görüntüleyicisi

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Tek tek gerekçeler](DESENLER.md) · Kararlar (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**27 konumda da “Görüntüleyicisi” için kaynağın çözümlemesini korumayı öneriyorum.** İki araç adının son sözcüğünde **görüntüle + yici + si** dizisi ortak. Dış çekim, araç adının cümlede neye bağlandığını gösteriyor.

| Son sözcük | Olay Görüntüleyicisi | Kapanma Olayı Görüntüleyicisi | Cümledeki görevi |
|---|---:|---:|---|
| Görüntüleyicisi | 7 | 1 | Beş doğrudan özne, “aracı” ile bir geniş özne, ayrı “ile” ile bir araç bildirimi. Uzun ad “tarafından” ile veriyi sağlayanı gösteriyor. |
| Görüntüleyicisi’ni | 7 | 0 | Beş kullanma, bir başlatma ve bir çalıştırma eyleminin nesnesi. |
| Görüntüleyicisi’nin | 7 | 0 | Beşinde iyelikli bir ada, ikisinde “görüntülediği” sıfat-fiiline bağlanıyor. |
| Görüntüleyicisi’nde | 3 | 0 | İşlemin yapıldığı ortam. |
| Görüntüleyicisi’ndeki | 2 | 0 | Güvenlik günlüğünü niteleyen sıfat. |
| **Toplam** | **26** | **1** | **Tek teknik belgede 27 farklı cümle.** |

## “-nde” ve “-ndeki” ayrımı

| Konum | Cümleden bölüm | Bağlantı |
|---|---|---|
| 2.1.5544/11 | Olay Görüntüleyicisi’**nde** olay günlüklerini gözden geçirin. | Günlükler nerede gözden geçiriliyor? Araçta. |
| 2.1.904/12 | Olay Görüntüleyicisi’**ndeki** güvenlik günlüğü**nü** görüntüleyin. | Hangi günlük? Araçtaki günlük. Görüntülenen nesne günlük. |
| 2.1.2003/7 | … bu olayları Olay Görüntüleyicisi’**ndeki** Güvenlik günlüğü**nde** görebilirsiniz. | Hangi günlük? Araçtaki günlük. Olaylar nerede görülüyor? Günlükte. |

[Desen kayıtları](DESENLER.md) araç adı ad olarak kalıyor. [Desen kayıtları](DESENLER.md) `CASE_LOC + REL_KI_ADJ` sıfat oluşturuyor. Nitelenen günlük öbeği kendi görevine göre ayrıca belirtme veya bulunma eki alıyor. Özellikle 2.1.5544’te araç adından hemen sonra bir isim gelmesi, tek başına niteleme kanıtı oluşturmuyor.

## Uzun adın sınırı

> Kapanma Olayı Görüntüleyicisi tarafından sağlanan verileri kullanarak …

Kaynakta **kapa + n + ma**, **olay + ı** ve **görüntüle + yici + si** yolları kayıtlı. “Kapanma Olayı” iç tamlamasında **-ı**, daha geniş adın sonundaysa **-si** iyelik biçimi. P299’daki okuma (yerel kayıt) bu ayrımı destekliyor. “Tarafından sağlanan” yapısında araç, veriyi sağlayan öğe.

Aynı belgede “Kapanma Olayı” ifadesini 15 kez **İzleyicisi**, yalnız bir kez **Görüntüleyicisi** izliyor. Bu dağılım tek başına yazım yanlışını veya aynı araca gönderme yapıldığını kanıtlamıyor. Özgün adı korudum.

## P21 adayları

- **8 kesmesiz konum** için sekiz yolun biri kaynakla eşleşiyor. Kimlikleri `218449 + 224312 + 224066`.
- **19 kesmeli konumda** `NO_NATIVE_PATH` var. Önbellekte “-ndeki” biçimi için dört, diğer üç kesmeli yazılışın her biri için iki ilk çözümleme var. Dördünde de son yol sayısı sıfır.
- Aynı belgede kesme sonrasında “ndeki” veya “ndaki” ile biten 14 konumun onunda kaynak yolu mevcut. Örneğin “İlkesi’ndeki” için `İlke + si + ’ + nde + ki` kayıtlı. “-ki” tek başına aday yokluğunu açıklamıyor.

P300’deki yedi “olayları” okuması ayrı bağlandı. Altı eski değişiklik önerisi yeniden sayılmadı. Yeni bir seçici hatası veya eğitim düzeltmesi kaydedilmedi.

Arşivde 26.493 adres ve 299 kart var. Bu aşamadaki 273 TRAIN adresinden 171’i yeni. İnceleme geliştirme amaçlı ajan taslağıdır. P21, kaynaklar ve eğitim etiketleri değişmedi. Kapalı TEST açılmadı. Deney çalıştırılmadı.

## P314 önerisi

[Desen kayıtları](DESENLER.md) örneğini karşılaştıralım. Bilgi kaydetme ve görüntüleme eylemlerinin hangi ada bağlandığını inceleyelim. P313’teki tek uzun “Görüntüleyicisi” örneğini karşılaştırma için saklayalım.
