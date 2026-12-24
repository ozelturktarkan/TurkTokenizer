# P294 · Zorunda ve zorundasın

[Desen kayıtları](DESENLER.md) · [D100–D109](DESENLER.md) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**89 TRAIN konumunun tamamında kaynak yolu mevcut.** P21 her birinde dört aday sunuyor. İç değerlendirme, CALIB ve DEV’deki 39 kayıtlı seçimin dördünde başlangıç kaynaktan farklı. Dördünde de iyelik, bulunma, zaman ve kişi işlemleri kaynakla aynı.

## “Zorundasın” nasıl ayrılıyor?

| Bağlam | Eğitim tablosundaki sayı | A3 başlangıcı | Sonraki ID’ler |
|---|---:|---|---|
| FIFA kurallarına **uymak zorundasın** | İç eğitimde 0 | zor/NOUN · 77569 | 224058, 223509, 222856, 223753 |
| Repertuara **sadık kalmak zorundasın** | Tam TRAIN’de 1 | zor/ADJ + ZERO_NOUN · 73948 | 224058, 223509, 222856, 223753 |

İki kayıt da **zor + u + nda + ∅ + sın** biçimini veriyor. -u üçüncü tekil iyelik, -nda bulunma ve -sın yüklemin ikinci tekil kişi eki. ∅, COP_PRESENT için kaydedilmiş boş yüzey. Sıfattan adlaşma işlemi ZERO_NOUN ayrıca bir ID taşımıyor.

Kaynak iki cümlede de sıfattan adlaşmayı tercih ediyor. P23’teki inceleme (yerel kayıt) ilk örneğin kök gösterimini açık bırakmış. P294’te de iki başlangıçtan birini bütün aileye dayatmadık.

## Görülmüş ve görülmemiş yazılışlar

| Bölüm | Konum | Tam yol eşleşti | Yalnız başlangıç farklı |
|---|---:|---:|---:|
| İç değerlendirme | 14 | 13 | 1 |
| CALIB | 11 | 9 | 2 |
| DEV | 14 | 13 | 1 |

[Desen kayıtları](DESENLER.md) yazılışı bulunan 35 konumun tamamında seçim kaynakla eşleşti. Kalan dört konumda doğrudan ad seçildi. Bunlar iç değerlendirmede **zorundasın**, CALIB’de iki **zorundalar** ve DEV’de **zorundadırlar**.

Bu dört konumun her birinde, başka bir kök sözcükle bile aynı kaynak türü ve işlem dizisini taşıyan bir eğitim kaydı bulunamadı. Görülmemiş yazılış ile görülmemiş desenin etkisini ayıramıyoruz. Üstelik CALIB’deki “zorundasın” için tam TRAIN’deki tek tanık, iç değerlendirmedeki “uymak zorundasın” cümlesi. Bu gözlemler geliştirme verisine dayanıyor.

[Desen kayıtları](DESENLER.md) P21 eşleşen 13 yolu kabul etmiş. “Geçmek zorundadırlar” için farklı yolu reddetmiş. Bu ailede DEV yanlış kabulü yok. P250’de karşılaştırılan üç sistem ve P251–P255 bu konumda BPE kullanmış.

## Cümledeki desen

- **Sol taraf** · 89 TRAIN örneğinin tamamında hemen önceki sözcük eylem adı. 52’si -mak, 37’si -mek ile bitiyor. 11 CALIB ve 14 DEV konumundaki sol sözcüklerde de INF_MAK kayıtlı. İç değerlendirmedeki 14 konum TRAIN’e dahil.
- **Kişi ve zaman** · 22 biçimde “zorunda” üzerinde yüklem çekimi var. 11 şimdiki bildirme, sekiz geçmiş ve üç genel bildirme.
- **Sağ taraf** · Ek yüklem çekimi taşımayan 67 “zorunda” konumunun 42’sini kaynakta kal, 14’ünü ol kökü izliyor. Altısında noktalama, beşinde başka etiketler var.

[Desen kayıtları](DESENLER.md) içindeki 32 ayrı yüzeyde de soldaki sözcük -mak veya -mek ile bitiyor. BOUN’da “yemek” bir kez ad etiketli. Dış kaynaklarda “zor”, “zorun” ve “zorunda” lemmalarıyla farklı çözümlemeler bulunuyor. Aileyi bulmak için sol komşu yararlı bir ipucu. Kök türünü tek başına belirlemiyor.

## P295 önerisi

[Desen kayıtları](DESENLER.md) cümlesinde “kalayım” kaynakta **kala/NOUN** üzerinden çözülmüş. **kal/VERB + TAM_OPT + AGR_1_SING** hem P15 hem P21 adayları arasında var. “Zorunda kalmak” örnekleriyle birlikte incelemek üzere ajan önerisi (yerel kayıt) olarak sakladık. 42 kal sayımına eklemedik.

## Kapsam

310 arşiv adresinin altısı P293’ten geldi. 304 adres ve 10 kart eklendi. Toplam **21.754 kayıt ve 109 kart**. Adres sayısı bağlam sözcüklerini de içeriyor. Kaynak etiketleri, P21 ve önceki arşivler korundu. Model çalıştırılmadı, eğitim yapılmadı ve kapalı TEST açılmadı. Çalıştırılacak paket yok.
