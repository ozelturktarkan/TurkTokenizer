# P531 · Yöntem

## Deney alanı

P530’un 20261222T183933958481Z koşusundaki ek kararı yeniden üretilir. Her cümlenin uygun konum dizini ve P530’daki bütün kayıt alanları denetlenir. Kural mantığı P529’daki beş önceki gerekçeyi dört gruba ayırır. Gruptaki her konum aynı koşullardan geçer. Bir konumun doğru, yanlış veya ölçüm dışı olduğu karar işlevine iletilmez. Adres, etiket, seçici sonucu ve inceleme listesi karar kanıtı olarak kullanılmaz.

P21 adayları, P501 gözlemleri, P508 önbelleği ve önceki algoritmalar yereldir. Bir değişim için seçilen yol P21’in özgün adaylarında ve P527 karşılaştırma havuzunda bulunmalı, varsa kişi kısıtını karşılamalıdır. Birden çok seçenek kalırsa eski karar korunur. Kök, çatı, yeterlik, olumsuzluk ve kişi, aynı fiil çözümlemesi üzerinden denetlenir. Sözlük kökü ve adın çokluğu ayrı rakiplerdir.

## Aynı taramadaki beş koşul

| Koşul | Sınanan varsayım |
|---|---|
| ek30 | Önceki temel karar. |
| sinir31 | Aynı kayıt içinde tekrarlanan başlık ile büyük harfli yeni başlangıç çekimli yargıyı destekleyebilir. |
| dar31 | Başlık koşuluna, tamlayanla birlikte iyelikli aktarım biçimini veya içerik adıyla bağlantılı nesne ya da tamlayan ve sonraki yüklemi ekler. |
| ek31 | Dar koşula nispeten zayıf işaretler ekler. Özel ad dizisi, iyelikli çoğul baş, içerik adı, yeterlik ve derece öbeği, durum değişimi ya da sözlük adıyla yarışan niteleme karşılaştırılır. |
| rakip31 | Doğrudan ek30’dan başlar. Büyük harf, kişi ekli biçimden sonra olası ad, tarz öbeği, sözlük adıyla iyelik veya çoğul rakibi gibi tekil işaretlere fazla ağırlık vermenin maliyetini ölçer. |

Kararlar otomatik olarak birleştirilmez. Başlıkta hedefi içeren en az üç farklı yazımın tekrarı, arada bir ila üç birim ve kayıt başına yakınlık aranır. Arama her yönde 24 birimle sınırlıdır. Sayı ve ayrı yazılmış tırnak yalnız yazım tekrarında dikkate alınır. Ham metin, korunmuş aralıklar ve sözcük sınırları değiştirilmez. Yerel çözümlemede solda dört, sağda yedi sözcüğe kadar kesintisiz P526 penceresi kullanılır. Kopukluk, noktalama, grup değişimi veya tanımlı bağlaçta durulur.

“Duruma gelmek” önündeki gelecek biçiminin çekimli fiil sayılması tartışmalı bir ek varsayımdır. Dar koşul bu geçişi yapmaz. Durum değişimi örnekleri kaynak incelemesinde ayrıca işaretlenir. “Şekilde” önünde toplu çekime geçişin etkisi yalnız gevşek koşulda incelenir.

## Olası kaynak sorunları

İzler kapandıktan sonra P435 kaynak yolları açılır. Ölçülebilir gelecek konumlarında aynı P530 yolunun ve hemen sağındaki aynı yazımın farklı kaynak yollarıyla etiketlenip etiketlenmediği kontrol edilir. Aynı kısa pencere daha geniş bağlamların özdeş olduğunu göstermez. Önceden belirlenen on “şekilde” örneği her iki yöndeki eşleşmelerle birlikte izlenir.

Ayrıca zaman veya tarz öbeğinden önce çekimli fiil etiketi, yönelmeli durum adı ve “gelmek”, iyelikli baştan önce sözlük adı ile fiil rekabeti, farklı kökte fiil bağlantısı, başlık tekrarı, yönelmeli başın yükleme bağlanması ve eski 14 inceleme kaydı işaretlenir. Her işaret bir inceleme gerekçesidir. Hata kararı verilmez. Aynı konum birden fazla gerekçe alabilir. `kaynak_adaylari.tsv` adres başına tek satır verir. `kaynak_ozeti.tsv` gerekçe sayılarını ayrıca gösterir. Hiçbir işaret puandan düşülmez. Kök eksiği bulunan iki konum hem tek öneri doğruluk oranının hem kaynak işaretlerinin dışındadır.

## Sayım

- 937 konumun 386’sı uyuşmazlık, 549’u koruma ve ikisi kök eksiğidir. Diğer 77 gelecek konumunda P530’un 40 kararı, diğer 36 kazanım ve “olacağı projede” örneği korunur. “Depolanacağı sürücüde” 36 kazanımdan biridir.
- 11.613 ana konumda tek önerisi puanlanabilen 7.632 konum temel alınır. 6.753 doğru ve 879 yanlış vardır. 879 yanlışın 493’ü bu aşamanın hedefi dışındadır.
- Her koşulda 6.753 eski eşleşmeden kaybedilenler, 386 hedefte düzelenler, farklı yanlışa geçenler ve ölçüm dışı değişimler ayrı sayılır. Yeni toplam, 6.753 ile geri kazanımın toplamından kayıpların çıkarılmasıyla bulunur. Beklenen iyileşme sayısı önceden sabitlenmez. 6.204 sabit korumada veya 284.294 dış konumda değişiklik denetim hatasıdır.
- 100 çelişki, 1.834 kişi kontrolü, 41 zarf, 257 seçici eşleşmesi, 17 risk, 14 çoğul baş ve eski inceleme grupları ayrıca izlenir. Örtüşmeler yeniden toplanmaz. 32 çıktı makbuzla doğrulanır.

Bu, daha önce incelenen TRAIN verisindeki geliştirme ölçümüdür. Yeni veri üzerindeki başarım ölçülmez. Bu paket eğitim veya üretime aktarım yapmaz.
