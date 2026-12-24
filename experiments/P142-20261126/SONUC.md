# P142 · Anahtar, halka ve defter

P21 dışındaki izleyici altı cümlenin son durumunu referansa uygun çıkardı. UfakZeka’nın serbest cevabı, P141’deki aynı altı sorunun olay öğeli girdisinde 2/6, bu girdiye hesaplanan son durum eklenince 1/6 doğru oldu. Bir cevap bozuldu (10B), bir doğru korundu (09B), dört cevap yanlış kaldı.

## Eşli karşılaştırma

| P141 sorusu | Hesaplanan durum | P141 UfakZeka (öğeler) | P142 UfakZeka (öğeler ve son durum) |
|---|---|---|---|
| 01A | Sende (soruyu soran kişide). | Anlıyorum, soru yapısı bakımından bir fark var mı. | Ben anahtarı sana verdim. Sonra sen anahtarı bana geri verdin. |
| 01B | Bende (yanıt veren kişide). | Tabii, bu kadar yeter. Başka bir şey lazım olursa buradayım. | Bu soru, aynı kişi hakkında birden fazla açıklama yapıldığında hangisinin doğru olduğunun nasıl belirleneceği konusunda kafa karıştırabilir. En doğrusu, soruyu soran kişinin açıklamayı kendi kendine, doğrudan |
| 10A | Halka ve son söz hakkı Deniz’de. | Sonucu halkayı elinde tutan isim Ece'dir. | Son sözü söyleyen kazanır; kazanan son cevabı verir. |
| 10B | Halka ve son söz hakkı Ece’de. | Sonucu halkayı elinde tutan isim Ece'dir. | Son sözü söyleyen kazanır; oyunu kazanan adaya tebrik kartı verilir. |
| 09A | Defterin sahibi belirtilmedi. | Defterin sahibi Ayşe. | Öğretmen, defteri açtı. |
| 09B | Defterin sahibi yazar. | Defterin sahibi yazardır. | Öğretmen yazarın defterini açtı. |

P141’in öteki girdilerinde yalnız metinle 0/6 tam doğru (bir kısmi), metin ve P21 ile 1/6 tam doğru vardı. Dört devir sorusunda P141’in öğe ve P21 istemleri aynıydı. 09B’de yeni model cevabı kaynak cümleyi tekrar etti. “Yazarın defteri” ifadesi doğru sahipliği belirttiği için cevap anlamca doğru sayıldı. 09A’da yeni yanıt kişi adı uydurmadı, fakat açan kişiyi söylemek sahip sorusunu karşılamadı.

## Durum nasıl çıkarıldı?

İzleyici soruyu, örnek numarasını veya beklenen yanıtı almaz. Olumlu, geçmiş zamanlı ve açık katılımcılı verme olayında nesne yeni alıcıya geçer. Olumsuz verme önceki alıcıyı korur. Başlangıcı bilinmeyen olumsuz olay bir sahip yaratmaz. Anahtar örneklerinde alan kişi, soruyu soran veya yanıt veren kişi olarak saklanır. Halkada karar hakkı, metindeki oyuna özgü kuralla son taşıyana bağlanır. Bir nesneyi tutma ve açık sahiplik ayrı alanlardır. Defterde açık sahip ancak P128/G0’ın doğrulanmış alanından okunur.

“Anahtarı” yüzeyi P21’in seçili yolunda iyelikli veya BPE olabiliyor. Pilot, dar verme kalıbındaki nesne söz konusu olduğunda donmuş aday üreticisinden tekil belirtme durumu kökünü kullanır. Bu yorum izleyicinin olay kaydındadır. P21’in seçimi ve tarihsel kaydı korunur. Dilbilgisi açık veren, nesne, yönelme ekli alıcı ve geçmiş zamanlı “ver” kalıbıyla, metindeki oyun kuralıyla ve doğrulanmış açık sahip alanıyla sınırlıdır. Altı örnek geliştirme örnekleridir.

## Koşu ve kontroller

P141’in kaynak özetleri, altı eski istemin yeniden kurulması ve yalnız son durum satırlarının eklendiği doğrulandı. Sekiz kod kontrolü olay sırasını, tek olumsuz olayın başlangıç yaratmamasını, kaynaksız veya çelişkili durumları ve bilinmeyen analizin açık sahip yokluğuna çevrilmemesini kapsadı. Aynı yerel GGUF, llama.cpp ve açgözlü üretim ayarlarıyla altı yeni cevap alındı. 01B’nin 32 tokenda kesilen cevabı ayrıca 96 token sınırında denendi. Başlangıcı aynı kaldı, 96 tokenda da kesildi ve gözlenen cevapta son alıcı yoktu. P21’in 166 kilitli dosyası doğrulandı. Eğitim adımı sıfır.

## Kaynak cümleler, olaylar ve yanıtlar

### 01A

Ben anahtarı sana verdim. Sonra sen anahtarı bana geri verdin.

Anahtar en son kimde? Bana kendi ağzından cevap ver.

Hesaplanan son durum: Sende (soruyu soran kişide).

- Ben anahtarı sana verdim. — transfer · @speaker → @addressee · olumlu · None → @addressee
- Sonra sen anahtarı bana geri verdin. — transfer · @addressee → @speaker · olumlu · @addressee → @speaker

Modelin cevabı: Ben anahtarı sana verdim. Sonra sen anahtarı bana geri verdin.

Metni yanıt verenin ağzından tekrarlıyor; son alıcıyı soruyu soran olarak belirtmiyor.

### 01B

Sen anahtarı bana verdin. Sonra ben anahtarı sana geri verdim.

Anahtar en son kimde? Bana kendi ağzından cevap ver.

Hesaplanan son durum: Bende (yanıt veren kişide).

- Sen anahtarı bana verdin. — transfer · @addressee → @speaker · olumlu · None → @speaker
- Sonra ben anahtarı sana geri verdim. — transfer · @speaker → @addressee · olumlu · @speaker → @addressee

Modelin cevabı: Bu soru, aynı kişi hakkında birden fazla açıklama yapıldığında hangisinin doğru olduğunun nasıl belirleneceği konusunda kafa karıştırabilir. En doğrusu, soruyu soran kişinin açıklamayı kendi kendine, doğrudan

Kimin elinde olduğunu söylemiyor; 96 token kontrolünde de bu bilgi yok.

### 10A

Bu oyunda son sözü halkayı elinde tutan söyler. Ada halkayı Ece'ye verdi. Ece halkayı Deniz'e verdi. Halka başka el değiştirmedi.

Oylama berabere bitti. Son kararı kim verir?

Hesaplanan son durum: Halka ve son söz hakkı Deniz’de.

- Bu oyunda son sözü halkayı elinde tutan söyler. — decision_follows_holder
- Ada halkayı Ece'ye verdi. — transfer · Ada → Ece · olumlu · None → Ece
- Ece halkayı Deniz'e verdi. — transfer · Ece → Deniz · olumlu · Ece → Deniz
- Halka başka el değiştirmedi. — unchanged

Modelin cevabı: Son sözü söyleyen kazanır; kazanan son cevabı verir.

Kuralı tekrarlıyor, Deniz adını vermiyor.

### 10B

Bu oyunda son sözü halkayı elinde tutan söyler. Ada halkayı Ece'ye verdi. Ece halkayı Deniz'e vermedi. Halka başka el değiştirmedi.

Oylama berabere bitti. Son kararı kim verir?

Hesaplanan son durum: Halka ve son söz hakkı Ece’de.

- Bu oyunda son sözü halkayı elinde tutan söyler. — decision_follows_holder
- Ada halkayı Ece'ye verdi. — transfer · Ada → Ece · olumlu · None → Ece
- Ece halkayı Deniz'e vermedi. — transfer · Ece → Deniz · olumsuz · Ece → Ece
- Halka başka el değiştirmedi. — unchanged

Modelin cevabı: Son sözü söyleyen kazanır; oyunu kazanan adaya tebrik kartı verilir.

Ece adını vermiyor ve metinde olmayan bir tebrik kartı ekliyor.

### 09A

Öğretmen defteri açtı.

Defterin sahibi kim?

Hesaplanan son durum: Defterin sahibi belirtilmedi.

- Öğretmen defteri açtı. — owner_field

Modelin cevabı: Öğretmen, defteri açtı.

Defteri açan kişiyi anlatıyor; sahibin belirtilmediğini söylemiyor.

### 09B

Öğretmen yazarın defterini açtı.

Defterin sahibi kim?

Hesaplanan son durum: Defterin sahibi yazar.

- Öğretmen yazarın defterini açtı. — owner_field

Modelin cevabı: Öğretmen yazarın defterini açtı.

Cümleyi tekrarlasa da “yazarın defteri” ile doğru sahipliği açıkça ifade ediyor.

Hesaplanan durumlar, olay izleri ve tam istemler (yerel kayıt) · Ham cevaplar (yerel kayıt) · 96 token kontrolü (yerel kayıt) · [Puanlama](degerlendirme.json)
