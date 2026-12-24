# P242 · Yönelme ve gelir gelmez bağı

Dört hedefte A3 doğru fiziksel fiil yolunu **4/4** kez seçti. Yeni A2 bu yolu **0/4** kez yayımladı.

| Hedef | Bağ | P241 rota ve ID | P242 A3 öneri ID’leri | P242 A2 puanı | P242 rota ve ID |
|---|---|---|---|---:|---|
| 2013-06-19 · göreve | var | BPE [1758] | [216957, 224237, 223729] | 0,440654 | BPE [1758] |
| 2013-07-07 · göreve | var | BPE [1758] | [216957, 224237, 223729] | 0,439397 | BPE [1758] |
| 2013-12-20 · iktidara | var | BPE [1758] | [216957, 224237, 223729] | 0,440990 | BPE [1758] |
| 2014-01-22 · göreve | var | MORPH [216933] | [216957, 224237, 223729] | 0,437333 | BPE [1758] |

A2 eşiği 0,876515. Dört hedefin 4 tanesinde diğer tüm konumların ID’leri korundu.
Hedeflerde beklenen bağlam okuması gel/VERB + TAM_AOR + AGR_3_SING, fiziksel ID’leri [216957, 224237, 223729]. Dört özgün ParlaMint etiketi de gelir/NOUN.

## Kontroller

| Grup | P241 ile aynı rota ve ID | Yeni bağ tetiklendi |
|---|---:|---:|
| Gerçek gelir/NOUN | 6/6 | 0 |
| İster istemez | 6/6 | 0 |
| Açık yönelme bağı olmayan gelir gelmez | 2/2 | 0 |

Korunma, hedef sözcüğün ve cümledeki diğer tüm sözcüklerin P241 ile aynı çıktıyı üretmesidir. “İster istemez” grubunun P241 tabanında iki eski BPE → fiil geçişi vardır.

## A2 kalibrasyon tanıkları

| CALIB | Belge | Konum | Sağ fiil kanıtı | Yeni bağla değişen | Kullanılabilir etiketli / doğru |
|---|---:|---:|---:|---:|---:|
| Öğrenme | 24 | 15987 | 2 | 0 | 0 / 0 |
| Eşik | 17 | 11349 | 0 | 0 | 0 / 0 |

Eşik belgelerinde yeni bağla seçilen yol için kullanılabilir etiketli tanık çıkmadı. Bu panel, bağın bağımsız isabetini ölçmüyor.

P185 sabit tabandır. Dört hedef daha önce incelenmiş TRAIN örnekleridir. Her konumun önerisi, A2 gerekçesi, puanı ve yayım ID’leri koşudaki `decisions.json` dosyasındadır.
