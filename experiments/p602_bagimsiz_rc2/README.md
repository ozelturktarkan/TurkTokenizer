# P602 · TürkTokenizer P601 · v0.2.0-rc.2

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Rapor](SONUC.md) · [Son kullanıcı kılavuzu](dagitim/README.md)

Windows x64 üzerinde `BASLAT.cmd` ile başlatın. P145'in mevcut Python 3.11 ortamı yerel dosyaları doğrular ve paketi oluşturur. Kurulum denetimi ZIP'in içindeki kurucuyu kullanarak proje dışındaki geçici klasörde yeni bir sanal ortam kurar. Yerel NumPy 1.26.4 ve SciPy 1.14.1 wheel dosyalarıyla çevrimdışı kurulum yapılır. Var olan kullanıcı ortamlarına paket kurulmaz.

## Dağıtım

- Arşiv adı `TurkTokenizer-P601-0.2.0rc2-win64.zip`. Python dağıtımı `turktokenizer-p601`, içe aktarım adı `turktokenizer_p601`. Python sürüm gösterimi `0.2.0rc2`.
- `plan.json` içinde P572'nin 248 çekirdek dosyası, P601'in 109 ek Python kaynağı ve motor kimliğini içeren bir dosya bulunur. 358 çekirdek dosyası içinde P21 kilidindeki 166 dosya korunur. Tarihsel modül yolları, kilitli incelemeler, eğitimden türetilmiş destek tabloları ve model kayıtları korunur. Yeni değerlendirme metinleri, cevap anahtarları, P601 parti dosyaları ve karşılaştırma günlükleri arşive girmez.
- P572'deki dokuz kaynak bildirimi ile iki bağımlılık arşivi yerel kopyalarından okunur. SHA-256 listesi, ayrı ZIP özeti ve wheel kayıtları oluşturulur. Dağıtımın kullanıcı girişleri `KUR.cmd` ve `kur.py`.
- Kurulumun ardından `pip check`, CLI sürümü, Türkçe bir cümlede CLI ve API eşitliği, on API örneği, modül yolları ve geri çözüm sınanır. İzole Python istemcisi çalışma alanı dosyalarının açılmasını ve ağ bağlantısı girişimlerini denetler. Bu denetim yalnız Python istemcisini kapsar.

## Karşılaştırma

1. Dış denetleyici P601'in `20261224T161924778211Z` koşusunu ve parti makbuzlarını okur. Kurulu motor yalnız ham cümleleri alır.
2. 51 partide 1.985 DEV ve 512 P225 cümlesi işlenir. 99.675 ID'nin sırası, özgün metne geri çözüm, aralıklar, rota, seçilen anahtar, güven bilgileri, P571 tabanı, aday yolları, değişiklikler ve veto izleri karşılaştırılır. Zaman değerleri karşılaştırmaya katılmaz.
3. 23.478 DEV ve 4.972 P225 konumunun her biri için aralığa giren parçalar, seçim ve ID dizisi karşılaştırılır. 110 bölünmüş konum da kapsamdadır. İki hizasız kabul ayrıca denetlenir. 238 kazanımın 222 tekil dizi, 12 sabit dizi ve dört çoklu yol alt grubu izlenir. Yalnız tam eşleşmede P601'in 22.259 doğru kabulü, 21.680 doğru dizisi ve 150 yanlış kabulü korunmuş sayılır.
4. `COMPLETE` birebir eşleşmeyi, `MISMATCH` çıktı farkını, `FAILED` teknik sorunu gösterir. Cümle farkları `karsilastirma.json`, konum farkları `farklar.tsv`, tüm konumlar `konumlar.tsv.gz` içinde yer alır. Yalnız aday veya güven farkı varsa konum farkları boş kalabilir.

## Kesintiden sonra

`runs/<koşu>/run.log` ve `kurulum.log` ilerlemeyi gösterir. Kesintiden sonra aynı başlatıcı yeni ve temiz bir ortam kurar. Arşiv, kaynak parti, sürüm ve kayıt özetleri doğrulanan tamamlanmış partiler kullanılır. Sonuç makbuzu mevcutsa tekrar kurulum yapılmaz.

Bu bir regresyon ve dağıtım denetimidir. Yeni etiket puanlaması, eğitim, kalibrasyon, kapalı TEST veya yayın yapılmaz. Projedeki kararlı sürüm ve önceki ön sürüm korunur. Yalnız sonuç denetiminden geçmiş ZIP ile ayrı `.sha256` dosyası paylaşım için adaydır.
