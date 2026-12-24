# P145 · UfakZeka ile dört koşullu eğitim

Amaç, P21 bilgisinin bir küçük model tarafından **eğitimle kullanılabilirliğini** ölçmek. Bu ilk paket sınırlı, sentetik bir geliştirme pilotudur. Genel Türkçe anlama üstünlüğü veya bağımsız insan değerlendirmesi iddiası taşımaz.

Model: `ufakai/ufakzeka-1`, sabit revision `5c27a9a435eed8f90fe01367a3c4d60afd56900a`. Gerçek ağırlık sayısı gömmeler dahil 182.492.928, BPE boyutu 40.960. Yaklaşık 365 MB BF16 safetensors, Qwen3 mimarisi, 4.096 bağlam. Yerel GPU RTX 4070 12 GB. İndirme dosyaları LFS SHA-256 veya Git blob özetiyle doğrulanır.

| Koşul | Girdi |
|---|---|
| C0 | Ham cümle + soru |
| C1 | C0 + P21'in mevcut adaylarının yüzey bölümlemesi |
| C2 | C1'deki aynı adaylar + kök, sözcük türü ve ek işlevleri |
| C3 | C2 + aynı adaylardan hesaplanan cümle ilişkileri |

P21'in fiziksel çıktısı, A1/A2/A3, sözlüğü, 345.127 ID'si ve kilidi korunur. Kabul edilmemiş adaylar kesin doğru gibi sunulmaz. C1–C3 aynı aday envanterini görür; hiçbir kola referanstaki doğru adayı gizlice vermeyiz. İlişkiler P143 `anlam.py` dosyasının bire bir kopyasından gelir. Bu küçük çözümleyici genel Türkçe sözdizimi çözümleyicisi değildir.

İlk hibrit biçim, bu bilgiyi UfakZeka'nın **kendi değişmeyen BPE'siyle kısa metinsel kayıtlar** olarak kodlar. Yeni token veya embedding satırı eklenmez. Bu, öğrenilmiş vektörel yan kanal değildir; bunun için ayrı bir deney gerekir. Önce bilgi kullanımını ölçerek ek bir mimari değişkeni dışarıda tutarız.

Eğitimde dört model aynı checkpoint'ten ve aynı LoRA başlangıcından başlar. Rank 16, alpha 32; attention ve MLP doğrusal katmanları uyarlanır. Ana ağırlıklar BF16 olarak donuktur; adaptörler eğitilir. 4-bit kuantizasyon yoktur. Yalnız yanıt ve tur-sonu tokenları kayba girer; istem ve padding maskelenir. Bütün kollarda aynı örnek sırası, hedef yanıtlar, adım sayısı, microbatch 2, biriktirme 4 ve 512 konumlu tensör kullanılır. Gerçek süre, dolu token sayısı ve GPU belleği ayrıca ölçülür. Aynı padding boyutu tam eşit FLOP iddiası değildir.

Veri: 80 eğitim bağlamında 224 soru, 40 geliştirme bağlamında 112 soru. Eğitim ve geliştirmede nesne/kişi aileleri ayrıdır; cümle ve aile örtüşmesi sıfırdır. **Şablon yapıları ortaktır**, bu nedenle geliştirme bölümü bağımsız doğal dil testi değildir. Etiketler ajan tarafından yazılmış üretim kurallarından gelir. Mevcut 84 metin ve kapalı TEST kullanılmaz/değiştirilmez.

Sahiplik, veren, alıcı ve bozulma/kaybolma soruları vardır. `Telefonunu Ece'ye verdim` gibi örneklerde ikinci/üçüncü kişi sahiplik belirsizliği korunur. Açık sahip yokluğu ayrıca temsil edilir. Olumsuzluk, edilgenlik, çok olaylı takip ve geniş sözdizimi bu pilotun kapsamı dışındadır; bunlar sonraki veri aşamasında ayrı aileler olmalıdır.

**Ölçüm sınırı:** Bu sentetik pilotta P143 çözümleyicisi bütün referans alanlarını zaten doğru çıkarıyor. C3'ün kazancı bu bilgiyi okuma/yanıta dönüştürme becerisidir. Bu koşulda model yeni bir muhakeme problemi çözmüş sayılmaz. Çözümleyici tek başına tablosu veri manifestindedir. Aynı eğitilmiş adaptörde kanıt kaldırma ve farklı bağlamdan kanıt verme kontrolleri bulunur. Kontroller sonradan dağılım değişimi de oluşturur; tek başına nedensellik ispatı değildir.

## Çalıştırma

Proje kökünde PowerShell:

```powershell
# İşlev testi: her koşulda 4 gerçek optimizer adımı; başarı karşılaştırması değildir.
& .\experiments\p145_ufakzeka\RUN.ps1 -Mode smoke

# Sentetik geliştirme pilotu: her koşulda 128 adım, tüm 112 geliştirme sorusu.
& .\experiments\p145_ufakzeka\RUN.ps1 -Mode pilot -Seed 145
# Diğer önceden belirlenmiş tohumlar: 146, 147. En iyi tohumu seçmeyin.

# Veri/maskeleme/belirsizlik sözleşmeleri
& .\experiments\p145_ufakzeka\.venv\Scripts\python.exe -X utf8 .\experiments\p145_ufakzeka\test_contracts.py
```

Kayıtlı bir adaptörle yeni cümle denemek için (adaptör yolunda kendi koşu adınızı kullanın):

```powershell
& .\experiments\p145_ufakzeka\.venv\Scripts\python.exe -X utf8 .\experiments\p145_ufakzeka\infer.py --arm C3 --adapter .\experiments\p145_ufakzeka\runs\smoke-145-20261126\C3\adapter --text "Senin telefonunu Ece'ye verdim." --question "Telefonun sahibi kim?"
```

Buradaki smoke adaptörü yalnız dört güncelleme görür; kullanılabilir bir model veya üstünlük sonucu olarak değerlendirilmemelidir. Canlı giriş, cümleyi P21'in mevcut Python ortamında çözümler; modeli ayrı CUDA ortamında çalıştırır. Soru/cevap rol çıkarımına verilmez.

Her koşu yeni bir `runs/<ad>` dizini açar. Eski koşu üzerine yazmaz. Model dosyaları, veri ve hazırlama kaynakları özetle doğrulanır. P21'in 166 kilitli dosyası önce ve sonra doğrulanır; eğitim sırasında bellekteki donmuş ana model de kontrol edilir. Aynı GPU'da dört model sırayla çalışır.

Çıktılar: her kolun adaptörü, adım kayıpları, eğitim öncesi/sonrası ham yanıtları, kanıt kontrolleri ve bellek/süre özeti. Yanıtlar şıksız üretilir, deterministik exact-match ile puanlanır. Bu katı ölçüm eşanlamlı doğru yanıtları kaçırabilir; ham yanıtlar korunur. Kısa cevapların 32 token sınırına takılması ayrı kaydedilir.

## Yeniden kurulum

Kurulu genel Python paketleri değiştirilmez. Bu ortamın bağımlılıkları ayrıca kilitlenir.

```powershell
uv --cache-dir experiments/p145_ufakzeka/.uv-cache venv --python 'C:/Program Files/Python311/python.exe' experiments/p145_ufakzeka/.venv --no-project
uv --cache-dir experiments/p145_ufakzeka/.uv-cache pip install --python experiments/p145_ufakzeka/.venv/Scripts/python.exe torch==2.6.0 --index-url https://download.pytorch.org/whl/cu124
uv --cache-dir experiments/p145_ufakzeka/.uv-cache pip install --python experiments/p145_ufakzeka/.venv/Scripts/python.exe -r experiments/p145_ufakzeka/requirements.txt
python -X utf8 experiments/p145_ufakzeka/download_model.py
# Hazırlanmış veri yoksa, P21'in mevcut çalışma ortamındaki Python ile:
python -X utf8 experiments/p145_ufakzeka/prepare.py
```

## Araştırmanın sonraki aşaması

1. Bu paketle yükleme, gradient, maskeleme, aynı başlangıç ve kanıt kullanımını doğrula.
2. Genişletilmiş eğitimde karşıt kişi/iyelik/olumsuzluk, aktif–edilgen, sözcük sırası, çok olay ve bilinmeyen sahip örneklerini dengeli kullan. Doğru rol kayıtlarının yanında gerçek çözümleyici hataları ve kapsam dışı durumları koru. Altın rolü yalnız bir kola verme.
3. Yeni doğal metinleri belge ve içerik örtüşmesi açısından denetle; gerçek morfoloji/rol incelemesi al. Şablon ve belge aileleriyle ayrılmış değerlendirmeyi model/ayarlar donduktan sonra aç.
4. Üç tohumun tamamını; görev doğruluğu, grup düzeyinde belirsizlik, toplam eğitim/çıkarım maliyeti ve genel Türkçe regresyonuyla raporla. Veri eşitliği ve hesap bütçesi eşitliği ayrı deneylerdir.
5. Metinsel kanal faydalı bulunursa sözcük–BPE aralığına hizalanmış ek/rol embedding'i ve küçük bir adaptörü yeni sürümde dene. P21 yine sabit kalır. Tam cümleden çıkarılan ilişkileri otoregresif ön eğitimde geleceği sızdıracak biçimde kullanma.

Kaynaklar: [UfakZeka model kartı](https://huggingface.co/ufakai/ufakzeka-1), [Qwen3](https://huggingface.co/docs/transformers/model_doc/qwen3), [LoRA](https://huggingface.co/docs/peft/developer_guides/lora), [PyTorch paketleri](https://pytorch.org/get-started/previous-versions/).
