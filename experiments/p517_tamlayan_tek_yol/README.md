# P517 · Tamlayanın tek bir çözümleme yolunda doğrulanması

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Tek koşu yerel CPU’da çalışır. Eğitim ve ağ sorgusu yok.

[P516 incelemesinde](../p516_iyelik_obek_siniri/KOSU-INCELEMESI.md) 1.228 adreste kişi işareti vardı ama karar ertelenmişti. “Yayın adresini” içinde “yay” kökünün ilgi ekini “yayın” adına taşıyamayız. “Erişimin” içinde “erişim” adı ile “er” fiilinden türeyen aday ayrı ele alınmalıdır.

| Grup | Konum | Ne ölçülüyor? |
|---|---:|---|
| Ana | 1.059 | Tek bir yoldan desteklenen öneriler, ertelemeler ve iki yöndeki uyuşmazlıklar |
| Dış kontrol | 169 | 159 farklı kaynak yolu ve 10 eksik kaynak yolu |
| Koruma | 1.786 | 10 ikinci tekil ve 1.776 üçüncü tekil uyumu |
| Önceki sekiz ters işaret | 8 | Ana grupta kaynakla çelişen dört ikinci ve dört üçüncü tekil işareti |

Sekiz kayıt ana grubun içindedir. Bunlar daha önce öneriye dönüşmüş sekiz eski uyuşmazlıktan ayrıdır.

## Sonucu okuma

1. `SONUC.md` içinde P516 ham işaretini, P517 yol denetimini ve dar hedef karşılaştırmasını oku. Her satırda sabit üçüncü tekil sayısı aynı öneri adreslerine göre hesaplanır.
2. `ana_1059.tsv` içinde `paths` ilgi taşıyan özgün adayları, `rivals` diğerlerini, `identities` kök, başlangıç türü ve son türü gösterir. `owner_check` kaynakla sonradan yapılan karşılaştırmadır.
3. `eski_ters_8.tsv` ile `yeni_oneriler.tsv` tablolarını karşılaştır. `dis_169.tsv` ve `koruma_1786.tsv` ayrı tutulur. Aday listeleri JSON biçimindedir. Boş bir tabloda başlık satırı kalır.

`status.json` aşamayı ve `runs/<koşu>/run.log` günlüğü gösterir. `tarama.json` oluştuysa aynı başlatıcı önce izi doğrulayıp raporlamaya geçer. Tamamlanmış koşuda yalnız kayıtlar doğrulanır.

[Yöntem](YONTEM.md) · P516’da ertelenen işaretler (yerel kayıt) · [P21](../early/P021/README-STABLE.md) · Eğitim kararı (yerel kayıt)
