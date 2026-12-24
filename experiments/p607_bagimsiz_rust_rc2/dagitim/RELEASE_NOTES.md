# TürkTokenizer v0.2.0-rc.2 · Windows x64

Bu yerel sürüm adayında P185 ile P561-A/B seçicileri ve kendi kabul kapıları birlikte çalışır. P571 kabul kararlarını P601’in 21 bağlam adımı izler. Aynı adayın birden fazla fiziksel yolu varsa kodlanabilen temsilci seçimi korunur. TürkTokenizer kimlik uzayı 345.127 ID olarak kalır.

P606 araştırma programının çok kollu çıktısı, son kararı kullanan Rust komutlarıyla sunulur. Sürüm kimliği `v0.2.0-rc.2`, motor kimliği `P601-Rust` olur. P119/P128 uyumluluk akışı ayrıdır. Ayrıntılar [kullanım kılavuzunda](README.md) yer alır.

## Kaynak geçmişi

Temel Rust kaynakları TürkTokenizer’in `8e5ffc8affffe284e6a4f23a4d64ad797692b304` kaydından gelir. Önceki veri ve lisans bildirimleri geçmişteki dağıtımı da açıklar. Bu paket bağımsız Windows komut satırı uygulamasıdır. P129 gösterimi, değerlendirme metinleri, deney günlükleri ve Python çalışma ortamı dağıtıma girmez.

- P604–P606 değişiklikleri üç puanlayıcıyı, ortak kabul ve bağlam katmanlarını içerir. `native/src/engine/context_rules.rs` dosyasında dondurulmuş kural kaynaklarından üretilen Rust işlevleri bulunur.
- P607’de uygulama girişi, model doğrulaması, yerel arama dizini çözümü ve geri çözüm bağlantısı eklendi. Eski işlem arayüzü `legacy.rs` içinde korundu.
- Özgün kodun lisansı ve veri kaynaklarına ilişkin bildirimler [THIRD_PARTY_NOTICES.md](../../../THIRD_PARTY_NOTICES.md) ve licenses (yerel kayıt) altında korunmuştur. [Kural kayıtları](../../../registry/native-records.json) ayrıca dahildir.

Sürüm adayı geliştirme ve regresyon denetimleri için hazırlanmıştır. Yeni veya bağımsız metinlerde doğruluk iddiası içermez.
