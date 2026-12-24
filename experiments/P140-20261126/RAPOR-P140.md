# P140 · UfakZeka ile canlı TürkTokenizer karşılaştırması

Yerel `ufakzeka-1-f16.gguf` dosyası, modelin kendi sohbet şablonu ve tokenizer’ıyla CPU’da çalıştı. Kurulu LM Studio arka ucu `ufakzeka` ön-tokenizer’ını tanımadı. Resmî llama.cpp b12780 Windows CPU paketi yayımlanan SHA-256 ile doğrulanarak deney klasöründe kullanıldı. Model, P21 ve LM Studio kurulumu değiştirilmedi. [Canlı giriş](CANLI.cmd) · [Test kodu](canli.py) · [Model kartı](https://huggingface.co/ufakai/ufakzeka-1)

İki cümleye üçer soru soruldu. Her soruda iki bağımsız tek tur üretim yapıldı. Birinci girdi yalnız cümleyi, ikinci girdi ayrıca `turktokenizer.load_selected()` tarafından o cümle için kabul edilen kök, tür ve ekleri içeriyordu. Beklenen cevap ve hazır özne/sahip etiketi modele verilmedi. Aynı yönerge, açgözlü seçim ve 32 yeni token sınırı uygulandı. On iki üretimin hepsi modelin durma işaretiyle bitti. P21 her iki cümleyi de kayıpsız geri çevirdi.

Beklenen yalın, tek sözcüklü cevapla büyük-küçük harf ve uç noktalama işaretleri temizlenerek yapılan eşleşme iki koşulda da 0/6 oldu. Bu ölçüm, serbest yanıtların anlamsal değerlendirmesinden ayrıdır. “Ressam resmi sildi.” bağlamında “Resmi silen kimdi?” sorusuna P21’li yanıt “Resim çizen kişi” ifadesini içeriyordu. Aynı bağlamda sahip sorusuna sanatçının sahip olduğunu söyledi. “Yazar ressamın resmini sildi.” bağlamında P21, *ressamın* için CASE_GEN ve *resmini* için POSS_3_SING + CASE_ACC buldu. Model bu kanıtla sahibin ressam olduğunu söylemedi. Altı eşin istemleri ve cevapları (yerel kayıt) · Gerçek çözümlemeler ve koşu ayarları (yerel kayıt)

