# P428 · Yüklem kanıtının güvenilirliği

18 Aralık 2026 · Ana TRAIN · Tek paket · Yerel CPU · Ajan taslağı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Sonuç](SONUC.md) · [Yöntem](YONTEM.md) · [Hazırlık makbuzu](preparation.json)

[BASLAT.cmd](BASLAT.cmd) dosyasına çift tıkla. P145’in yerel Python ortamı kullanılır. Başlatıcı önce dosya özetlerini ve P21 kilidini doğrular. Ardından yapısal sınamaları ve 29 bağlantının karşılaştırmasını yürütür. P427 yeniden çalıştırılmaz.

P427’nin önerilen baştan sonraki beş konumu, noktalama sınırları ve kayıtlı adayları sabittir. P428 aynı 26 yüklem konumundaki 41 çekimli yolun bağlam desteğini sorgular. Bir yolun zayıflaması yalnız o yoldan gelen yüklem desteğini etkiler.

`LATEST_RUN.txt` son koşuyu, `LATEST_COMPLETE.txt` tamamlanan koşuyu gösterir. Günlük `runs/<koşu>/run.log` dosyasındadır. Aynı paket tamamlanmışsa başlatıcı makbuzu denetler. Yarım kalmışsa yalnız bu paketin karşılaştırmasını tekrar yapar.

| Dosya | İçerik |
|---|---|
| `SONUC.md` | Yöntemlerin karşılaştırması, sekiz okuma kontrolü ve kanıtı değişen bağlantılar |
| `inceleme.tsv` | 29 bağlantının iki uç adresi, bağlamı ve kararları |
| `baglar.jsonl` | Her yüklem konumunda korunan ve zayıflayan kanonik yollar |
| `kontroller.json` | Ayrı taşınan kaynak, önceki askılar ve kontrol grupları |
| `karsilastirma.json` | Cümleler, P427 kararları, yeni izler ve inceleme örnekleri |
| `result.json` | Yöntem ve belge sayımları, sınamalar ve ayrıntılı sonuçlar |
| `receipt.json` | Koşu kimliği ve altı çıktının SHA-256 özetleri |

Durum COMPLETE olduğunda “P428 bitti” demen yeterli. FAILED görünürse günlükten devam edebiliriz.
