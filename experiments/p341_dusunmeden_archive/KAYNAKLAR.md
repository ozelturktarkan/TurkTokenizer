# P341 · Kaynaklar ve sayım yöntemi

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Kartlar](desenler.json) · [Desen kayıtları](DESENLER.md) · [Dosya özetleri](receipt.json)

## Hedefler ve adresler

P340’ın sırası (yerel kayıt) dokuz sözcük adresi verdi. P339’daki kaynak (yerel kayıt), adaylar (yerel kayıt) ve bağlamlar (yerel kayıt) ile karşılaştırıldı. P262/23 (yerel kayıt) iç değerlendirmede önceden incelendi. P263 (yerel kayıt) sekiz iç eğitim konumunu aynı yazımın sayımında içeriyor. [P278](../p278_madan_guide/SONUC.md) kılavuzundaki sekiz örnek ayrılma, sıralama, eşlik eden durum ve kalıp karşılaştırmaları için kullanıldı.

- Tarama (yerel kayıt) P15 repaired-train içindeki 364.498 sözcük konumunu temel alıyor. Türkçe küçük harf dönüşümüyle tam biçim arandı. Dokuz eşleşme de kaynakta küçük harfli. Sonraki -maksızın ve -meksizin listesi ayrı bir son ek taraması.
- Bağlam (yerel kayıt) 28 tam cümle ile karşılaştırma konumlarının sağ ve solundaki en çok üçer sözcüklük pencereleri saklıyor. Toplam 56 cümledeki 572 farklı TRAIN adresi kaynak tablosunda (yerel kayıt) ve aday tablosunda (yerel kayıt) eşleşiyor. P23 düzeltmesi veya yansıtılmış etiketle örtüşme bulunmadı.
- P8 satırları (yerel kayıt) özgün yazım, etiket alanı ve aday kümesini saklıyor. Kaynak satırları birden başlıyor. Sözcük ve fiziksel birim dizinleri sıfırdan başlıyor. Örneğin 3.158.29/15 sözcüğü 3.158.29/30 birimiyle aynı hedefi gösteriyor. Karakter aralıklarında bitiş hariç. HTML vurgusu UTF-16 birimleriyle saklanıyor.

## İki adayın denetimi

P11 aday önbelleğinin (yerel kayıt) 27649. satırında “düşünmeden”, 27657. satırında “düşünmeksizin” var. Aday kanıtı (yerel kayıt) seçilen 46 yazım için önbellek, P21 farkları, sözlük ve kod satırlarını içeriyor. P21 fark kaydında bulunan beş biçim Etraflıca, cesaret, olabileceğinizi, olacağını ve uçarken. “Düşünmeden” için P11’deki iki yol da P21 üstverisiyle eşleşti.

Sözlük parçalarındaki (yerel kayıt) 176 yolun yüzeyleri ve kimlikleri P21’in 345.127 kimlikli sözlüğüne göre kontrol edildi. Kilit (yerel kayıt) korundu. P12 şablonlarında düşün, hisset ve araştır için özel dönüşüm bulunmadı. Kaynaktaki WithoutHavingDoneSo etiketinin CONV_MADAN karşılığı [morphology_p11.py](../early/P011/morphology_p11.py) içinde kayıtlı. “Düşünmeksizin” için yüzeydeki meksizin parçası CONV_MAKSIZIN kimliğini gerektiren ayrı bir karşılaştırma.

## Geçmiş, kararlar ve sınırlar

Hizalama (yerel kayıt) INNER, CALIB, DEV, BOUN TRAIN ve IMST TRAIN içinde birer tam eşleşme içeriyor. P259 kaydı (yerel kayıt) 15621. satırda. Geçmiş (yerel kayıt) P250–P255 paired dosyalarındaki aynı DEV kaydını 178. satırdan saklıyor. UD satırları BOUN 91067 ve IMST 38642. Kayıtlı seçimler ve eski DEV geliştirme amaçlı kullanıldı. Bağımsız değerlendirme yapılmadı.

İnceleme (yerel kayıt) dokuz hedef için yerel bağ, dış yüklem, kapsam, önceki kartlar ve tam çözümlemeleri içeriyor. Taslak (yerel kayıt) yedi uygulanmamış öneriyi saklıyor. İki açık kalıpta tercih alanları boş. Komşular (yerel kayıt) için ayrıca değişiklik sayılmadı. Sıradaki liste (yerel kayıt) 24 hedef içeriyor. “Düşünmeksizin” hem karşılaştırma hem sonraki hedef.

[Özetteki](summary.json) 583 adresin 572’si bu çalışmanın TRAIN tablosunda. INNER kontrolü bu sayıya dahil. CALIB ile DEV iki, UD iki, P278’deki eski karşılaştırmalar yedi ek adres getiriyor. P278 R016 zaten TRAIN tablosunda. P340’ın 39.481 adresine 428 yeni adres eklenince 39.909 adres oluyor. 569 eski kart ve 10 yeni kart korunuyor.

Bu arşiv ajan incelemesidir. Etiket yazımı, model çalıştırma, puanların yeniden hesaplanması veya kapalı TEST erişimi yapılmadı.
