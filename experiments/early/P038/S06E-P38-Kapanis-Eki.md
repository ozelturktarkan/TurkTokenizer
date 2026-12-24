# P38 kaynak incelemesi — kapanış eki

**104 yeni kaynak yakalamasından 72 aday eklendi; toplam havuz 574 adaya çıktı.** Ön incelemeden 509 aday geçiyor. Kaynak çeşitliliği kuralları uygulandığında 84 belgeli hedefin 65 yeri için aday kapasitesi var; bu bir doğruluk sonucu veya son küme seçimi değildir.

P37'nin 80 kayıtlık örtüşme kuyruğu incelendi: 61 kaydın uyarıları ortak ifade, başlık veya standart komutlardan kaynaklanıyordu; 19 kayıt ortak kaynak ailelerine bağlandı. Aynı aileden en fazla bir belge seçilebilir.

Genişletilmiş havuzdaki son üç açık çift de incelendi. Bunlar MDN WebSocket sayfalarındaki aynı bölüm başlıkları, gezinme makrosu ve standart API türü ifadesidir. Üç çiftin 16 eşleşmesinin her biri ham metin aralığıyla kayda bağlandı. Farklı API açıklamaları bu eşleşmelere dahil değil. Artık 197 çiftin 167'si ortak ifade/şablon gerekçesiyle açıklanmış, 30'u kaynak ailesi kısıtına bağlanmıştır. Açıklanmamış örtüşme uyarısı kalmadı. Bu sonuç yalnız taranan tarihçe kapsamındadır; tam bağımsızlık veya insan onayı anlamına gelmez.

Bu üç adayın makro sorunu devam ettiğinden seçim engelleri korundu. Kullanılabilir aday sayısı artmadı. İlk P38 makbuzu, raporu ve bütün ham uyarılar değişmeden duruyor; bu ek yalnız üç çiftin inceleme kararını tamamlar.

| Alan | Çeşitlilik kurallarıyla mevcut kapasite |
|---|---:|
| Sıradan Türkçe | 12/12 |
| Sohbet | 6/12 |
| Teknik metin | 10/12 |
| Özel ad / marka | 12/12 |
| Yabancı sözcük | 3/12 |
| Kod / URL | 10/12 |
| Bileşik sözcük | 12/12 |

**Darboğaz toplam metin sayısı değil, uygun bağlam ve kaynak çeşitliliği.** Öncelik, eldeki 22 MDN makro ve 3 WordPress kısa kod kalıntısını kaynağa uygun biçimde çözmek; güçlü yabancı sözcük bağlamlarını ve sohbet yayıncılarını çeşitlendirmek. Ayrıca 13 forum adayının yeniden kullanım dayanağı, 25 adayın yabancı sözcük odağı, bir belge içi tekrar ve bir idari duyuru seçim engeli olarak kayıtlıdır. Toplam 65 aday engellidir. Açık forum konuşmaları gündelik sohbet çeşitliliğini tek başına karşılamıyor.

Yabancı odak taramasında `mousepad` içindeki `mouse` gibi parça eşleşmeleri düzeltildi. Bu düzeltme yalnız kaynak örnekleme denetiminde yapıldı; tokenizer değişmedi. P21, A1, A3 ve BPE sabit. 16 yazılım testi; 574 adayın kaynak aralığı ve hash denetimi; 120 başarılı HTTP yakalamasının hash denetimi geçti. Kapanış eki ayrıca 16 eşleşmenin iki taraftaki 32 aralığını doğruladı. P37'nin 380, ilk P38'in 292 dosya hash'i korundu. Eğitim, model çıkarımı, insan gold'u veya kapalı TEST erişimi yapılmadı.

Güncel durum `results_architecture_p38/closeout/completion.json`; güncel inceleme kaydı ve çift kararları aynı `closeout` klasöründedir. Ham havuz `results_architecture_p38/reviewed-candidate-pool.jsonl.gz` olarak kalır. İlk rapor `S06E-P38-Kaynak-Incelemesi-ve-Hedefli-Genisletme.md` toplama ve lisans ayrıntılarını içerir; oradaki üç açık örtüşme kaydı bu ekle tamamlanmıştır. Sonraki değişiklikler yeni sürümde tutulmalıdır.
