# P344 · Kaynaklar ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Kartlar](desenler.json) · [Dosya özetleri](receipt.json)

## Kapsam

P343’ün listesi (yerel kayıt) beş hedef, bir sınır kontrolü ve 144 cümle içi adres verdi. P15 taramasında (yerel kayıt) Türkçe küçük harf dönüşümüyle 364.498 TRAIN sözcüğü içinden tam biçimler seçildi. Beş adres önceki listeyle eşleşti. Hareketsiz,tembel ayrı kaynak parçası olarak saklandı.

33 tam cümlede (yerel kayıt) 597 ayrı TRAIN adresi (yerel kayıt) var. Ana cümlelerle yakın çevreleri 253, virgüllü cümle 63, P343 ve habersizce karşılaştırmaları 29, sonraki 13 cümle 252 adres getiriyor. İki BOUN adresi eklenince toplam 599. P8 satırlarında (yerel kayıt) özgün yazım, etiket ve aday kümeleri karşılaştırıldı. Sözcük ve karakter dizinleri sıfırdan, dosya satırları birden başlar. Bitiş hariç. HTML vurguları UTF-16 birimleriyle saklanıyor.

İnceleme (yerel kayıt) her hedefin yerel öbeğini, dış yüklemini, anlattığı kişiyi ve alternatif adaylarını içeriyor. Gregor örneğinde dikilmiş yerel bağ olarak gösterildi. Buldu ile doğrudan bağ da saklandı. “Hiç”e bir olumsuzluk eki eklenmedi. Komşu kayıtlar (yerel kayıt) yerel bağ kontrolü içindir. [P343’ün kıpırdamadan önerisi](../p343_kipirda_archive/DESENLER.md) yeniden sayılmadı.

## Kaynak ile P21’in adayları

Aday tablosu (yerel kayıt) 28 adres içeriyor. İlk altı satır önceki dosyayla aynı. Seçilen önbellekte (yerel kayıt) 14 farklı yazım için 59 aday satırı var. Sözlük parçalarında (yerel kayıt) 44 farklı ID, kök ve ek yüzeyleriyle doğrulandı. P21 kilidi (yerel kayıt) korundu.

- P11 typed-train-candidates satırları kıpırtısız için 42655, hareketsiz için 34092, hareketsizce için 34094. Hareketsizce eski kayıtta yalnız ZERO_NOUN + CASE_EQU ile ad olarak tamamlanıyor. Eski adaylar (yerel kayıt) değişen dört yazımı saklıyor.
- P21 train-gap-records 7663 eski eksikliği gösteriyor. Candidate-delta 2426 ve example-metadata 19174 güncel anahtarları gösteriyor. Eski boşluk ile geri kazanımı kanıtta (yerel kayıt) ayrı tuttum.
- [morphology_p11.py](../early/P011/morphology_p11.py) satır 35, 37 ve 38 kaynakta Without, Ly ve AsIf adlarını eşliyor. [grammar_p21.py](../early/P021/grammar_p21.py) satır 26, sıfat tabanında tarz eki için ADV, AsIf için ADJ üretiyor. Adlandırmadaki CONV_CASINA bu örneğin fiil köklü olduğunu göstermiyor.

Dağılım (yerel kayıt) iki açık koşulla seçilmiş P15 kaynak satırlarını saklıyor. Birinci kümede seçilen etiket +Without ile, yüzey dört -sIz biçiminden biriyle bitiyor. İkinci kümede seçilen etikette Without sonrasında türetim var ve yazım -sızca, -sizce, -suzca veya -süzce ile bitiyor. Bu ikinci kümedeki 30 kayıtta aynı tabandan hem Adj + AsIf hem Adverb + Ly seçeneği doğrulandı. İki sayım da bu koşullara bağlı. 531 veya 30 kaydın tümü için bağlamsal karar verilmedi.

## Sınır ve karşılaştırma

INNER kaynak satırı 24645 (yerel kayıt) 3.279.26/35’i üç birime ayırıyor. Birim hizalaması ve P259 satırları (yerel kayıt) 24072 ve 24073 sözcük birimleri 72 ve 74’ü saklıyor. Virgül 73 numaralı birim. P259’da ikisi de unaligned. Bu iki kararın etiketli kaynakla doğruluğu ölçülemiyor. Geçmiş kaydı (yerel kayıt) ilk seçimleri koruyor. Yeni bir bölme, sınır izni veya çalışma zamanı kararı uygulanmadı.

Hizalama kayıtları (yerel kayıt) ana yazımlar için INNER, CALIB ve DEV’de sıfır tam sözcük eşleşmesi gösteriyor. BOUN TRAIN 8121 ve 125902. IMST TRAIN’de tam eşleşme yok. UD adreslerinde @ sonrasındaki değer sözcüğün karakter başlangıcıdır. Ayrı next_inner alanı yalnız P345 için saklandı.

[Özet](summary.json) önceki açık incelemeleri de taşıyor. Sonraki sıra (yerel kayıt) 13 sessizce konumu ve aday tablosunu içeriyor. Arşiv geliştirme amaçlı. Eğitim, eşik değişikliği ve model ölçümü yapılmadı.
