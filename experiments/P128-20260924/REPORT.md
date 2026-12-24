# P128 — Adaya bağlı YÖNT çekirdeği

COMPLETE / engineering PASS. Küçük model eğitimi veya genel Türkçe anlama üstünlüğü ölçülmedi.

128 mühendislik senaryosu geçti. 24 ajan yazımı cümlede donmuş P119 analiz, bütün adaylar, puanlar ve ID eşitliği; mevcut BPE ID ve ham geri dönüş kontrolleri geçti.

G0 durum dağılımı: {"G0_CONSENSUS": 11, "G0_AMBIGUOUS": 1, "NO_G0_PLAN": 6, "OUT_OF_SCOPE": 6}. Sıfır plan doğal cümlenin yanlış olduğu anlamına gelmez. G0 dışı adaylar ayrıca saklanır; oybirliği yalnız ilan edilen gramer ve aday havuzuna bağlıdır.

## Örnek çıktılar

- Çocuk kitabı okudu. → özne=Çocuk, nesne=kitabı, yüklem=oku (G0 koşullu rol yanıtı).
- Kitabı çocuk okudu. → özne=çocuk, nesne=Kitabı, yüklem=oku (G0 koşullu rol yanıtı).
- Öğretmen öğrenciyi gördü. → özne=Öğretmen, nesne=öğrenciyi, yüklem=gör (G0 koşullu rol yanıtı).
- Öğretmeni öğrenci gördü. → özne=öğrenci, nesne=Öğretmeni, yüklem=gör (G0 koşullu rol yanıtı).
- Çocuk kapıyı açtı. → özne=Çocuk, nesne=kapıyı, yüklem=aç (G0 koşullu rol yanıtı).
- Kapıyı çocuk açtı. → özne=çocuk, nesne=Kapıyı, yüklem=aç (G0 koşullu rol yanıtı).
- Çocuk öğretmenin kitabını okudu. → özne=Çocuk, nesne=kitabını, yüklem=oku (G0 koşullu rol yanıtı).
- Öğretmenin kitabını çocuk okudu. → özne=çocuk, nesne=kitabını, yüklem=oku (G0 koşullu rol yanıtı).
- Öğretmen çocuğun kitabını okudu. → özne=Öğretmen, nesne=kitabını, yüklem=oku (G0 koşullu rol yanıtı).
- Çocuk kitabını okudu. → özne=Çocuk, nesne=kitabını, yüklem=oku (G0 koşullu rol yanıtı).
- Çocuk öğretmeni gördü. → özne=Çocuk, nesne=öğretmeni, yüklem=gör (G0 koşullu rol yanıtı).

## Sınırlar

- Yalnız açık Nom özne, Acc nesne, olumlu etkin basit geçmiş ve isteğe bağlı bir Gen tamlayan; bütün sözcükler kapsanır.
- Cevap birliği tam morfolojik aday birliği değildir; örnek tanık ayrı alandadır. Gizli iyelik sahipleri çözülmez.
- İsim/nesne morfolojisi ve çerçeve envanteri eksik olabilir. Arama eksikse kesin sonuç yok. Sözdizimsel özne semantik eyleyen kanıtı değildir.
- Çerçeveler ajan yazımı araştırma verisidir. Örnekler insan gold veya bağımsız değerlendirme değildir.
- BPE yalnız tokenlaştırıcıdır; burada BPE’ye bir anlam başarı puanı atanmamıştır. Aynı bağlayıcı BPE+eşdeğer morfolojiye de verilebilir.
- Süreler aynı süreçte ve aynı metinlerde sıcak bileşen tanılamasıdır: BPE encode ile morfoloji audit+bağlayıcı farklı işler yapar; genel hız iddiası kurulmaz.

## Sonraki karar

Kapalı TEST kullanılmadan, bu bağlantıları gerçekten tüketen mekanizma ve eşit bilgi/bütçe kontrolleri tasarlanmalı. P127'nin başarısız yardımcı morfoloji öğretimi aynen büyütülmemeli. Otomatik yeni deney başlatılmaz.
