# P541 · K16.2 kararları ve genel kapanış

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. [Durum](status.json) ilk açılışta READY gösterir. Aynı komut önce deneyi, ardından kayıtlı sonuçlarla genel kapanış denetimini yürütür. Yerel P145 Python ortamını kullanır. Eğitim, otomatik üretim değişikliği ve ağ erişimi yoktur.

## İlk koşudan sonra yapılan düzeltme

İlk koşu `Kişi desteği olmadan` sınamasında TRAIN taramasından önce durdu. İlk sağ yüklemin iki kez sayılmasını önleyen düzeltme altı yeni sınamayla birlikte hazırlandı. Önceki paket ve günlük (yerel kayıt) saklandı. Aynı başlatıcı yeni hazırlık kimliğiyle ayrı bir koşu klasörü açar.

## Tek deneyde neler inceleniyor?

[P540 incelemesindeki](../p540_gelecek_riski_ve_bpe/KOSU-INCELEMESI.md) dört grupta 40 kayıp, beş kazanım, bir farklı uyuşmazlık ve 100 güçlü niteleme işareti bulunuyor. 146 konumun yanında 894 karşılaştırma konumu izlenir. P539’un 6.981 eşleşmesinin 40’ı odakta, 6.941’i odak dışındadır. 27.512 TRAIN cümlesindeki 295.907 uygun konum yeniden taranır. [Yöntem](YONTEM.md)

## Koşuyu takip etme

- Komut penceresi koşu klasöründeki `run.log` yolunu yazar. `status.json` son aşamayı ve koşu kimliğini gösterir. İlk işlem kaynak, paket ve P21 doğrulamasıdır.
- `COMPLETE` görüldüğünde `SONUC.md` P541 karşılaştırmasını, `KAPANIS.md` ise genel envanteri ve kapanış önerisini gösterir. Ayrıntılar `runs` altında `LATEST_COMPLETE.txt` dosyasındaki kimliğe ait klasörde tutulur.
- Aynı komut, tamamlanmış izi doğrulayabilirse taramayı yeniden başlatmadan ölçüme devam eder. Sonuç makbuzu varsa dosyaları yeniden doğrular. Kaynak özeti değişirse durur. Sorun olursa ilk hata ile koşu kimliği günlükte bulunur.

Kapanış raporu eğitim kararını kendiliğinden yürürlüğe koymaz. Tekrarlı TRAIN ve geçmiş iç değerlendirmelerden bağımsız başarı ya da dil modeli kazancı çıkarılmaz.
