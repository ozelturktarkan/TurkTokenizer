# P607 · Windows x64 bağımsız Rust sürüm adayı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Sonuç](SONUC.md) · [Dağıtım kılavuzu](dagitim/README.md)

[BASLAT.cmd](BASLAT.cmd) ile kullanıcı koşusunu başlatın. Önceki deneylerdeki yerel P145 Python ortamı ve Rust MSVC araçları paketi oluşturup denetler. Dağıtımın çalışması için Python, pip, Cargo ve proje klasörü gerekmez. Kurulum veya indirme yapılmaz. Derleme ilerleme satırları arasında birkaç dakika sürebilir.

## İşlem sırası

1. P21 kilidini, P603 kaynak ve dosya listesini, P606 inceleme makbuzunu, üç kolun kimliklerini, sekiz model dosyasını ve 21 adımlı kural kaynağını doğrula. Bağlam kodunu yeniden eğitmeden aynı Rust kaynak kopyasına bağla.
2. Önceki deney girişlerini dışarıda bırakarak Windows x64 uygulamasını derle. Dosya adları ve içerikleri açıkça seçilir. 16 P81 verisi, P111 dizini, P84 BPE karşılaştırma verisi, P128 çerçeveleri ve sekiz P606 model varlığı uygulama ile taşınır. P81’e ait sözlük, ID ve iç BPE seçimi sabittir. ZIP kaynaklarını, kullanım kılavuzunu, lisans ve atıf kayıtlarını içerir.
3. ZIP ve özetini oluştur. Proje dışındaki yeni bir geçici klasöre çıkar. İçerik listesini ve her dosyayı doğrula. Rust programını boş bir çalışma dizininden sınırlı PATH ile başlat. Geliştirme dizinine ait ayarlar aktarılmaz. Eski arama dizini değişkeni kasıtlı olarak var olmayan bir konuma yöneltilir. Aynı Windows kurulumu kullanılır. Bu denetim ayrı bir bilgisayar veya sanal makine testi değildir.
4. Sürümü ve 27 çalışma dosyasını doğrula. Geçici kopyada eksik model, yanlış ID ve bilinmeyen işlem denetimlerini yap. Eski P119, P84 ve YÖNT girişlerini, Türkçe, birleşik Unicode, korunan aralık, emoji, boşluk ve satır sonu örneklerini sına.
5. Yeni Rust motoruna her cümleyi ayrı `encode` ve `analyze` istekleriyle gönder. Tam ID sırasını ve `decode` sonucunu denetle. Kaynak etiketleri, adresleri ve P606 yanıtları motorun isteklerine girmez.
6. 51 parti kapandıktan sonra P606’nın kaydedilmiş son kararları, ara değişiklikleri, fiziksel yolları ve puanlarıyla karşılaştır. P606’daki ölçüm sözleşmesini kullanarak kaynak adreslerini yeniden say. Aynı sayıda farklı konumun tutması yeterli olmayacak. Puan farkı için 1e-12 mutlak tolerans ve tam eşitlik ayrı raporlanır.

| Hedef | P606 referansı |
|---|---:|
| DEV + P225 cümlesi | 1.985 + 512 |
| Kaynak konumu | 23.478 + 4.972 |
| Karakter aralığı | 65.129 |
| Sıralı token kimliği | 99.675 |
| P571’e göre kazanım | 238 |
| Doğru kabul / yanlış kabul | 22.259 / 150 |
| Doğru tekil dizi / ölçülebilir | 21.680 / 21.781 |
| Yanlış engelleme / tarihsel eşleşme | 27 / 489 |

## Koşu kayıtları

[Durum kaydındaki](status.json) `run` klasöründe `run.log`, `rustc.log`, `rust.log`, `derleme.json`, `paket.json`, `kurulum.json`, `iz_makbuzu.json`, `konumlar.tsv.gz`, `farklar.tsv.gz`, `sonuclar.json` ve `receipt.json` bulunur. Başarılı denetimde yerel dağıtım adayı `TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip` ve yanındaki `.sha256` dosyasıdır. Kaynak panel, karşılaştırma izleri ve günlükler ZIP kapsamı dışındadır.

Yarım kalan koşu aynı hazırlık kimliğiyle tekrar açılabilir. Paket ve derleyici kimlikleri ile kaynak imzaları eşleşen kapalı partiler korunur. Başlatıcı tamamlanan koşuyu tekrar çalıştırmaz. Çıkış kodu 0 başarıyı, 1 çalışma hatasını, 2 tamamlanan ölçümde eşleşmeme durumunu gösterir.

Bu işlem geliştirme ve regresyon denetimidir. Eğitim, kalibrasyon, kapalı TEST, kararlı P21 değişikliği, ana README değişikliği veya yayın adımı yoktur.
