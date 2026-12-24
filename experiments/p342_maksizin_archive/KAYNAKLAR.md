# P342 · Kaynaklar ve doğrulamalar

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Makbuz](receipt.json)

## Kaynak ve kapsam

P341 sırası (yerel kayıt) ve [Desen kayıtları](DESENLER.md) 24 hedef ve 165 yakın bağlam adresi verdi. P15 repaired-train içindeki 364.498 sözcükte Türkçe küçük harfe dönüştürülmüş son ek taramasında aynı 24 adres bulundu. Tarama (yerel kayıt) iki sorguyu ayrı tutuyor. İkinci sorgu kıpırda ile başlayan biçimleri buluyor.

Bağlamlar (yerel kayıt) 24 hedef cümlesinin bütün sözcüklerini içeriyor. 555 sözcük adresi var. P343 için ayrılan dokuz cümleden biri P342’ye ortak. Birlikte 32 cümlede 641 ayrı kaynak adresi (yerel kayıt) bulunuyor. P8 satırları (yerel kayıt) özgün biçim, etiket ve aday kümelerine göre denetlendi. Sözcük ve karakter dizinleri sıfırdan, dosya satırları birden başlar. Bitiş dizini hariç tutulur. HTML vurguları UTF-16 birimleriyle saklanır.

İnceleme (yerel kayıt) cümle, hedef, yerel öbek, bağlandığı eylem, bunların karakter aralıkları ve gerekçeleri içeriyor. Karşılaştırmalar (yerel kayıt) Gregor çiftini ve yalnızca tek sözcüğü değişen iki izin cümlesini saklıyor. Taslak (yerel kayıt) yazıma uygun son eki, kaynak kökünü koruyan yolu ve varsa bağlamsal tercihi ayrı tutuyor. Tam yolun açık kaldığı 1.15.155/16 konumunda tercih boş.

## Adaylar ve eski kayıtlar

- P341 aday tablosundan (yerel kayıt) 24 hedef kaydı (yerel kayıt) aynen taşındı. Son ikisinde eğitim üstverisi alanları boş bırakıldı. P21 tarama kodu (yerel kayıt) boşluk taramasına iç eğitim belgelerini alıyor. 3.174 ve 3.322 belgeleri iç değerlendirmede. İki anahtarın kaynağı P21 inner-aligned-source satır 17161 ve 28363.
- [morphology_p11.py](../early/P011/morphology_p11.py) satır 34, WithoutHavingDoneSo etiketini CONV_MADAN ile eşliyor. Kod ve sözlük satırları (yerel kayıt) ile 24 kayıtlı anahtar karşılaştırıldı. Önbellek (yerel kayıt) P341’in önbelleğinden 14 özgün yazım içeriyor. 48 fiziksel yolun (yerel kayıt) 29 farklı parça kimliği sözlük, anahtar ve yüzeyle eşleştirildi. -maksızın 223356, -meksizin 223359. P21 kilidi (yerel kayıt) sabit.
- P259 satırları (yerel kayıt) 16679 ve 27721 numaralı kayıtlar. İki absent sonucu eski kaynak anahtarlarıyla ilgili. P21 CALIB 17128 “tanımaksızın”, DEV 18115 “durmaksızın”. P250–P255’in her birinde aynı DEV kaydı paired satır 1542’de. Kayıtlı ilk yol ve BPE çıkışı geçmişte (yerel kayıt) ayrı izleniyor.
- Hizalama ve UD (yerel kayıt) dört P21 kaydının yanı sıra yalnız BOUN ve IMST TRAIN karşılaştırmalarını içeriyor. BOUN satırları 16255, 16990, 36852, 105616. IMST satırları 362, 8906, 8911. Son iki adres aynı cümlede “etmeksizin”in ayrı geçişleri. UD adresinde @ sonrasındaki sayı karakter başlangıcıdır.

## Arşiv sayımı

[Özetteki](summary.json) 651 adres, 641 TRAIN bağlam adresi, P341’deki bir Gregor kontrolü, iki CALIB/DEV kaydı ve yedi UD konumundan oluşuyor. İki INNER adresi 24 hedefe dahil. Eski kayıtlar tekrar sayılmadı. [Kartlar](desenler.json) tek konumu farklı sorular altında gösterebilir.

P343 sırası (yerel kayıt) sekiz yeni inceleme ve bir kontrol içeriyor. 1.18.117 cümlesindeki “uğraşmadan” P262/4 (yerel kayıt) içinde değerlendirilmişti. Sonraki hedef aynı cümledeki “kıpırdatamazsınız”. Devam listesi P15 kaynaklarını taşıyor. P341 aday tablosu bu ailenin tamamını kapsamaz.

Bu çalışma mevcut arşivin ajan incelemesidir. Eğitim, seçim veya performans ölçümü çalıştırılmadı. Eski INNER ve DEV kayıtları geliştirme karşılaştırması olarak saklandı.
