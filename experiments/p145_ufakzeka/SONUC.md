# P145 · Yerel eğitim hazırlığı ve işlev denemesi

26 Kasım 2026. UfakZeka'nın safetensors checkpoint'i indirildi, dört koşullu LoRA eğitim hattı RTX 4070 üzerinde çalıştırıldı. **Bu kayıt hazırlığın çalıştığını gösterir; morfoloji veya model üstünlüğü sonucu değildir.**

P21'in 166 kilitli dosyası hazırlık öncesi ve eğitim sonrası doğrulandı. P21'in fiziksel tokenları, A1/A2/A3 bileşenleri, sözlüğü, kilidi ve genel giriş noktası değişmedi. UfakZeka'nın 40.960 tokenlı BPE'si ve 182.492.928 ana parametresi de korundu. Her koşul aynı başlangıçtan 5.210.112 LoRA parametresini eğitti.

| Koşul | Eğitim güncellemesi | Eğitim süresi | PyTorch tepe eğitim belleği | Son yanıt kaybı |
|---|---:|---:|---:|---:|
| C0 · metin | 4 | 6,00 sn | 2,016 GiB | 3,570 |
| C1 · bölümleme | 4 | 5,64 sn | 2,014 GiB | 3,499 |
| C2 · ek işlevleri | 4 | 5,68 sn | 2,014 GiB | 4,907 |
| C3 · ilişkiler | 4 | 5,58 sn | 2,014 GiB | 3,658 |

Süreler yalnız eğitim döngüsüdür; model yükleme, P21 hazırlama, üretimle değerlendirme ve disk kaydı dahil değildir. Bellek PyTorch'un ayırdığı tepe eğitim belleğidir; masaüstü ve diğer uygulamaların GPU kullanımı buna dahil değildir.

Her koşul aynı 32 eğitim örneği sunumunu gördü: 118 denetlenen yanıt/tur-sonu tokenı ve 16.384 padding dahil konum. Ana ağırlıkların bellekteki özetleri eğitim öncesi/sonrası eşleşti. Adaptör başlangıç özetleri dört koşulda aynı, son adaptörler başlangıçtan farklı. Bu, gerçek gradient/optimizer adımları atıldığını doğruluyor.

Hazırlık kümesi 224 eğitim ve 112 geliştirme sorusu içeriyor. Nesne/kişi aileleri ayrılmış olsa da üretim şablonları ortak; etiketler ajan taslağı. Rol çözümleyicisi bu dar kümede bütün cevap alanlarını zaten doğru çıkarıyor (224/224 ve 112/112). Dolayısıyla C3 burada öncelikle sembolik kayıt okuma becerisini ölçer.

İşlev denemesinde yalnız 11 geliştirme sorusu üretimle yoklandı:

| Koşul | Eğitim öncesi | 4 güncelleme sonrası | Aynı adaptörde kanıt çıkarılmış | Kanıt başka bağlamdan |
|---|---:|---:|---:|---:|
| C0 | 0/11 | 2/11 | — | — |
| C1 | 0/11 | 3/11 | 0/11 | 3/11 |
| C2 | 0/11 | 0/11 | 0/11 | 0/11 |
| C3 | 0/11 | 3/11 | 0/11 | 2/11 |

Bu kadar az güncelleme ve soru ile koşullar sıralanamaz; kanıt kullanımında güvenilir kazanım gösterilmiş değildir. Exact-match eşanlamlı cevapları kaçırabilir; ham cevaplar korunmuştur. Kayıp azalması tek başına doğru ek/rol kullanımının kanıtı değildir.

Metinsel kanalın maliyeti görünür: eğitim kümesinde hedef dahil ortalama gerçek dizi uzunluğu C0 54,2; C1 127,8; C2 263,2; C3 317,8 token. En uzun dizi 410; bütün kollarda ortak 512 sınırına sığdı ve kesme yapılmadı. Sabit padding nominal tensör boyutunu eşitler; gerçek etkin token ve çıkarım maliyetlerini eşitlemez.

Yedi sözleşme testi geçti: aday/ID değişmezliği, sorudan/yanıttan bağımsız kanıt, eksik adayda uydurmama, eksik aramada çekimserlik, sahiplik belirsizliği, kayıp maskesi ve sessiz kesmeyi reddetme. C3 adaptörü diskten yeniden yüklendi; önceden kaydedilmiş iki cevap bire bir üretildi.

Canlı giriş ayrıca eğitim kümesinde bulunmayan nesne/alıcı birleşimiyle çalıştırıldı: “Senin defterini Ayşe'ye verdim.” / “Defterin sahibi kim?” Dört güncellemelik C3 adaptörü **“Ayşe”** dedi; doğru okuma hitap edilen kişidir. Bu yanıt sahip–alıcı karışmasının sürdüğünü gösterir. Tek bir görülen geliştirme tanısıdır ve yukarıdaki 11 sorunun puanına eklenmedi. Canlı kayıt (yerel kayıt)

Bir sonraki ölçüm ayarı önceden `protocol.json` içinde: kol başına 128 adım, 145/146/147 tohumları; tüm geliştirme soruları, kanıt çıkarma/karıştırma kontrolleri. Bu daha uzun koşular bu hazırlık kaydının parçası değildir. Doğal dil genellemesi için ayrıca belge/içerik örtüşmesi denetlenmiş ve gerçek inceleme görmüş değerlendirme gerekir. Eski kapalı TEST açılmadı, 84 metin değiştirilmedi.

Dosyalar: [çalıştırma ve araştırma planı](README.md), [protokol](protocol.json), veri manifesti (yerel kayıt), koşu özeti (yerel kayıt), yeniden yükleme denetimi (yerel kayıt), [ortam sürümleri](environment-lock.txt).
