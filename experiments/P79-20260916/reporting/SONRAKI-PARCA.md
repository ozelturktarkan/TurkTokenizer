# P79 sonrası Python bağımlılık haritası

Bu bir sonraki deney için kaynak haritasıdır; P79 sabit sürümüne ek davranış katmaz.
Kullanıcı kararı: yoğun f32 ağırlıklarını koru; bit paketleme, nicemleme veya katsayı yeniden kurma yok.

## Ölçüm sonrası öncelik

P79 v1, 64 sözcüklük bileşen ölçümünde Python/Cython referansından yaklaşık %19 daha yavaş ve %19 daha fazla CPU tüketti. Performans yükseltmesi olarak kabul edilmedi. Önce aşağıdaki kopyalama/ayırma noktalarını profilleyip azalt; yeni uzun regresyondan önce bileşen CPU ölçümünü çalıştır. Doğruluk koruması ve f32 ağırlıkları aynı kalır. Aşağıdaki aday projeksiyonu, bu maliyet çalışmasından sonraki kalan taşıma parçasıdır.

## Sonraki bağımsız taşıma parçası: aday projeksiyonu

Çağrı sırası:
1. surface_candidates_p21.Analyzer.candidates(raw): artık P79 native analyze'dan gelen ham analizleri alır.
2. projection_paths_p21.native_paths: şema denetimi + fiziksel yüzey projeksiyonu + işlevsel olay yolları.
3. surface_candidates_p21: apostrof konumu; birleşik kök ve devralınan iyelik; yazım/ad okuması köken bilgisi.
4. typed_candidates_p21.filter_candidates: her analiz/final POS/lexical_structure anahtarı için P79 replay sonucunu önbelleğe alır ve olay kümesine üyeliğe göre süzer.

Gerekli kaynaklar:
- projection_p11.project, analysis_schema_s06e.validate_analysis
- morphology_p11.make_path ve functional_mid
- projection_paths_p21.native_paths (p21_family == asif istisnasını içeren seçili sürüm)
- surface_candidates_p21.quote_slot ve candidates
- typed_candidates_p21.filter_candidates
- Sabit compounds, compound_stems, spelling_aliases, name_readings açıklama tabloları

Kritik eşitlikler:
- Her adayın parts, events, key, final_pos, analysis_id ve registry_analysis değerleri.
- Kök/ek ID'leri ve UTF-8 geri dönüş; apostrof yalnızca izinli sınırda.
- İşlevsel ABILITY normalleştirmesi fiziksel kayıtları/izleri değiştirmez.
- Aynı anahtarlı adaylarda Python dict'in ilk eklenme konumu ve son değer davranışı; liste sırası.
- Aday açıklamaları ve birleşik kök bilgisi puanlama tercih anahtarına girer; alanlar sessizce atılamaz.
- Tipli filtre önbelleğinin anahtarı mevcut davranışla birebir kalır.
- Doğru aday sayısı veya kapsama artışı için kural/model değişikliği yapılmaz.

Kaynak etiketlerini okuyan morphology_p11.source_path/source_exact_key çalışma zamanı aday üretiminden ayrıdır. Bunları ana runtime'a taşımak zorunlu kabul edilmemeli; eğitim/etiketleme semantiği bu deneyin dışında kalır.

## Daha sonraki parça: cümle çalışma zamanı

Native bileşenler aynı süreçte birleştirilir: ham plan/sınır -> aday -> A3 -> A2 -> ID/codec -> sonuç nesnesi.
Python'a dönen ara ham analiz/aday JSON nesneleri ile kopyaları bu noktada azaltılabilir; bu bir ölçüm önerisidir, P79 sonucu değildir.
JSON alanları, karar gerekçeleri, güven skoru, iz ve UTF-8 geri dönüş aynı kalmalıdır.
turktokenizer.load_selected, releases/selected.json ve P21 lock değiştirilmedi. Deney API'si ayrı sürümde denenebilir.

## Ölçüm ayrımı

P79 RSS sadece native alt süreçtir. Doğrulayıcı Python modeli ve kalan uygulama nesneleri dışarıdadır.
Native kapsama yeni parçalar girince native RSS artabilir; bu tek başına toplam uygulama belleğinin arttığını veya azaldığını göstermez.
Son tam tokenizer ölçümü P70'dedir; P79 için bütün uygulama <10 MiB iddiası yoktur.
CPU deneyi kelime analizini ölçer; A3/A2 ve cümle uçtan uca hızını ölçmez.

## Ağırlıklara dokunmadan incelenebilecek kopyalar

Kaynak okuması (CPU profili veya ölçülmüş darboğaz iddiası değildir):
- src/rule_transition.rs::base, satır 21: geçiş reddedilmeden önce n.out() oluşturuluyor. İç durum ve özellik metinleri kopyalanıyor.
- src/rule_transition.rs::nominal_stage ve transition: belirli fazlarda Cow::Owned için Node kopyası oluşuyor.
- src/search_state.rs::node: paylaşılan geçmişten mevcut P78 Node arayüzüne geçerken geçici metin/özellik/bağlam kopyaları oluşturuyor.
- src/search_json.rs ve search.rs: JSON üretirken geçici String değerleri kullanılıyor.
- Bunları azaltmak kural kapsamını veya ağırlıkları değiştirmeyi gerektirmez; fakat özellikle kopya yerine referans paylaşımında yaşam süresi ve değişebilirlik dikkatle korunmalı.
- Önce ayrı profilleme ve aynı girdilerde CPU/bellek ölçümü yapılmalı. Bu satırlar P79 v1 sırasında değiştirilmedi; gözlenen hız sonucunun nedeni olarak sunulamaz.

