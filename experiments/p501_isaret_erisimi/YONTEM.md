# P501 · Aynı konumun dört görünümü

P417’deki 98 tanım 62 dalda 131 kez kullanılıyor. Üç yüzey işareti, altı hedef adayı gözlemi ve üç karşıt çift işareti için salt okunur bir tanım var. Kalan 44 sözdizimsel ve 42 anlamsal işaret için tabloda boşluk bırakılır. Bir kuralın bir işareti istemesi o kanıtın elde edildiğini göstermez.

## Ortak ölçüm alanı

P424’te kullanılan P11 ana önbelleği, P21 fark dosyasıyla güncellenerek bellekte okunur. P15 TRAIN’in 364.498 konumunda yalnız cümle ve belge kimliğiyle ham sözcükler alınır. Kaynak etiketleri ve eski aday tercihleri işaret üretimine verilmez. P21’in `source_view` yordamı sözcükleri tek boşlukla birleştirir. İkinci geçiş aynı oluşturulmuş metni `prepare_text` ile yeniden planlar. Bu karşılaştırma özgün metindeki kayıp boşluk çeşitliliğini geri getirmez.

Ayrı kontroller, tam eşlenmeyen parçalar, sözcük dışı birimler, sınır engeli, önbellek yokluğu, eksik arama ve boş aday kümesi ayrı sayılır. Dört görünüm aynı uygun konumlarda ölçülür. Kapsam dışı konumlar komşu kanıtı da olamaz. Üç yazım ve 52 eski aday eksikliği kontrol listesindedir. TRAIN’de bulunan kontrol adresleri ayrıca kaydedilir.

## Girdiler

1. **TRAIN** P417’nin `observe` yordamı ve tam kanonik aday kümeleriyle kayıtlı tanımı uygular.
2. **Ön geçiş** Ham birim sırası, aralıklar, aday anahtarları ve arama tamlığıyla tüm sözcükleri tek geçişte işler. P417’nin aynı biçim koşullarını kullanır. Komşuluğu ayrı yürütür.
3. **Teklif sonrası** P21’in `propose` yordamından dönen `candidate_keys` ve `search_complete` alanlarından aynı ön geçiş tekrarlanır. Bu alanlar bugünkü A3 çağrısından sonra döner.
4. **A3** Mevcut `checked_ranker` uyarlayıcısında geçici bir gözlemciye yalnız sözcük dizisi, sıra ve kanonik hedef anahtarları aktarılır. Tam arama bayrağı ve komşu adayları taşınmadığı için üç yüzey işareti ölçülür. Aday anahtarları iki kanaldaki kümeyle doğrulanır. Gözlemci sabit sıfırlar döndürür ve bunlar seçim yapılmadan atılır. P21 sıralayıcı ağırlıkları yüklenmez. Gerçek A2 kapısı ve çıktı üretimi çalışmaz.

Aynı önbellek ve ortak biçim tanımları kullanıldığı için bu sınama arayüz ve uyarlama farklarını yakalar. Yeni aday aramasıyla, bağımsız bir çözümleyiciyle veya gerçek kullanıcı trafiğiyle karşılaştırma yapmaz. Bir işaretin hiç görülmemesi yalnız bu kapsam için geçerlidir.

## Sayım ve izleme

`izler.jsonl` her cümlede kaynak sırasıyla konumları saklar. Bir dizge ölçüm dışı kalma nedenidir. Dört sayı TRAIN, ön geçiş, teklif sonrası ve A3 gözlemlerini kodlar. `girdiler.json` içindeki işaret sırasının sıfırdan başlayan her indisi ilgili bitin yeridir. A3 için yalnız ilk üç bit karşılaştırılır. Bir uyuşmazlık koşuyu gizlemez, adresiyle rapora girer.

P418–P500 arasında makbuza bağlı Python dosyalarının uygulama bölümlerindeki birebir işaret adları yardımcı dizindir. Hazırlama, sınama, raporlama ve ölçüm dosyaları bu dizine alınmaz. Dinamik adlar ve eşdeğer anlamlı kodlar gözden kaçabilir. Kodda geçen adı erişim veya başarı sayma.

P500 konumları izler kapandıktan sonra okunur. Solda tüm adayların P417’nin dar ad çoğulu koşulunu desteklemesi ayrıca sayılır. Sözcükte tek bir çoğul ilgi adayının olması yeterli değildir. 423 bağlantı sözdizimsel varsayımdır. Bu ölçüme göre aday eleme yapılmaz.
