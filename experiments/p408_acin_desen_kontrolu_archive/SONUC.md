# P408 · “Düzenleyicisi’ni Açın” yönergesinde ad nerede bitiyor?

[Üç kayıt](SENTEZ.md) · [Desenler](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Üç kullanımda da “açın”, aç- fiilinin ikinci çoğul kişi emir biçimi.** Dört sözcüklü araç adı “Düzenleyicisi” ile bitiyor. Adın sonuna gelen -ni bütün öbeği nesne yapıyor. Okuyucudan bu aracı açması isteniyor.

| TRAIN adresi | Son sözcük | P15 etiketi | Bağlam kararı |
|---|---|---|---|
| 2.1.658/4 | Açın | Özel ad | P308’in emir önerisi korundu. |
| 2.1.660/4 | açın | Emir | Kaynakla uyumlu. |
| 2.1.6010/4 | açın | Emir | Kaynakla uyumlu. |

Büyük harfli örneğin yazımı aynen kalıyor. Öneri yalnız etiketi kapsıyor. P308’in önerisi uygulanmadı ve yeni bir öneri olarak sayılmadı. İki küçük harfli kaydın cümlesi ve P21 bağlam imzası aynı. Üç adres, iki özgün metin ve büyük harf farkı kaldırılınca **tek yönerge** var.

## Aynı nesne, farklı emir

> Grup İlkesi Nesne Düzenleyicisi’ni **Açın**.
>
> Grup İlkesi Nesne Düzenleyicisi’ni **Başlatın**.

[Desen kayıtları](DESENLER.md) de son sözcük büyük harfle yazılmış ve P15 bunu emir olarak işaretlemiş. 2.1.6010’un hemen ardından gelen “Grup İlkesi Nesne Düzenleyicisi’nde” örneğinde aynı ad bu kez bulunma eki alıyor. İki karşılaştırma da adın sınırını destekliyor.

| Öbek | Nesne | Emir |
|---|---|---|
| [Desen kayıtları](DESENLER.md) | Aç’ı | tıklatın |
| [Desen kayıtları](DESENLER.md) | Aç seçeneğini | tıklatın |
| [Desen kayıtları](DESENLER.md) | Grup İlkesi Nesne Düzenleyicisi’ni | Açın |

Etiketin veya aracın adını belirlerken belirtme ekinin hangi sözcüğe geldiğine ve işlemi hangi fiilin bildirdiğine birlikte bakmak gerekiyor.

## Kısa kayıtta görünmeyen iki emir

Büyük harfli “Açın” için P21’in `ROOT_POS_GAP` kaydı P15’teki özel ad etiketine ait. Toplam beş aday bildiren kısa kayıt (yerel kayıt) ilk üç yolu saklıyor. Tam önbellekte (yerel kayıt) iki yazımın da beş aday anahtarı aynı. Kısa kaydın dışında kalan iki emir yolu şöyle ayrılıyor.

| Kök | Kişi | Büyük harfli parçalar | Yorum |
|---|---|---|---|
| aç- | İkinci çoğul | Aç + ∅ + ın | Aracı açma yönergesine uyuyor. |
| açın- | İkinci tekil | Açın + ∅ + ∅ | Aynı yazımı farklı kök ve kişiyle üretiyor. |

∅ yüzeyde harf bulunmayan parçayı gösteriyor. [Desen kayıtları](DESENLER.md) uygun yol `aç/VERB + TAM_IMP + AGR_2_PLUR`. Büyük harfli “Açın”da kök kimliği 41232, küçük harfli “açın”da 41233. Emir ve kişi kimlikleri 224146 ve 223844.

## Hemen soldaki sözcük ne söylüyor?

[Desen kayıtları](DESENLER.md) aynı teknik belgeden ve 81 farklı cümle metninden geliyor. P15’in 82 kayıtta da tercihi ikinci çoğul emir. Hemen önceki sözcüklerin etiketleri değişiyor.

| Soldaki kaynak etiketi | Konum |
|---|---:|
| Belirtme | 39 |
| Zarf-fiil | 22 |
| Yalın | 15 |
| Diğer | 6 |

“Mobility Center’ı **tıklatarak** açın” örneğinde nesneyle yüklem arasına zarf-fiil giriyor. Yedi “oturum açın” örneğinde de hemen solda “oturum” var. Bu nedenle bitişik bir belirtme eki, emir okuması için zorunlu koşul olamaz. Sayılar kaynak etiketlerini gösteriyor. Her sol komşu için ayrı bir karar verilmedi.

## Aday eksikliği ve devam

Üç [Desen kayıtları](DESENLER.md) P21 aday bulamamış. Bu eksiklikler nesnenin son sözcüğünde. Üç yüklemin her birinde uygun emir adayı var. Hedefler iç eğitimde ve kayıtlı değerlendirme kararı yok. A3’e hata veya başarı yazılmadı.

Bu ajan incelemesinde P21, özgün metin ve eğitim etiketleri korundu. Yeni deney veya eğitim yapılmadı. Kapalı TEST açılmadı.

**P409 önerisi** [Desen kayıtları](DESENLER.md) üzerinden “Düzenleyicisi” içindeki iyeliği ve ardından gelen hâl eklerini birlikte inceleyelim. Devam listesi (yerel kayıt) üç nesneyi de içeriyor.
