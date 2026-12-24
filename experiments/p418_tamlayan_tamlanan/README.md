# P418 · Ortak tamlayan–tamlanan algoritması

[Başlatıcı](BASLAT.cmd) · [Yöntem](YONTEM.md) · [Durum](status.json) · [Sonuç](SONUC.md) · [Hazırlık makbuzu](preparation.json)

**Sınanacak soru** — Aynı cümledeki açık bir tamlayanı ve iyelikli başını, hedef sözcükleri önceden belirtmeden ve seçilmiş yolu görmeden eşleştirebiliyor muyuz?

## Çalıştırma

1. Bu klasördeki **BASLAT.cmd** dosyasını çift tıkla. Projenin mevcut Python ortamıyla yerel CPU üzerinde çalışır.
2. İlerleme [status.json](status.json) ve `runs/<koşu>/run.log` içinde tutulur. Tamamlanınca durum `COMPLETE` olur ve [SONUC.md](SONUC.md) güncellenir.
3. “P418 bitti” demen yeterli. Aynı hazırlığın makbuzlu sonucu yeniden başlatılırsa dosya özetleri denetlenir ve sonuç yeniden kullanılır.

Bir hata olursa `LATEST_RUN.txt` son koşunun klasör adını verir. Başarılı koşunun adı `LATEST_COMPLETE.txt` içindedir. Ayrıntılar ilgili klasördeki `hedefler.json`, `baglar.jsonl`, `result.json` ve `receipt.json` dosyalarındadır.

## Hazır veri

[P391](../p391_bolumu_bolumunu_sentez_archive/SONUC.md) ve [P398](../p398_bolumu_kismi_sentez_archive/SONUC.md) arşivlerinin 53 ortak adresi bir kez sayıldı.

| Kaynak kapsamı | Konum |
|---|---:|
| bölümü / Bölümü | 53 |
| kısmı | 22 |
| bölümünü | 26 |
| Toplam | **101** |
| Aynı metin ve sözcük sırası tekilleştirilince | **98** |

97 cümlede 1.903 kaynak birimi var. Önceki taslaklarda 55 hedefe en az bir açık tamlayan bağlanmış. Birinde iki tamlayan var. Kalan 46 konumda bu tür bir bağ kayıtlı değil. Bu 46 örnek örtük iyelik ve belirtisiz tamlamalar da içeriyor.

Metinler (yerel kayıt) yalnız cümle kimliği ve sözcükleri içerir. Önbellek (yerel kayıt) yalnız yüzey, anahtar, arama durumu ve kaynak izini içerir. [Eski bağlar ve tercihler](karsilastirma.json) çıkarım dosyası kapandıktan sonra karşılaştırmada açılır. Algoritma bütün cümlelerde olası ilişkileri arar. Bu üç hedef yazımı algoritma içinde tanımlanmadı.

Bu yerel geliştirme çalışmasında A1, A2, A3, P21, eğitim etiketleri ve sözlük değişmez. Eğitim ve kapalı TEST yok. Önceki taslaklarla uyum bağımsız başarı ölçümü sağlamaz.
