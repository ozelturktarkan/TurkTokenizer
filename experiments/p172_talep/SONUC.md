# P172 · Arzın talebi karşılayamaması

| Koşul | Arz örneğinde iyelik desteği | Yıldırım örneğinde üç yol eşleşti |
|---|---:|---|
| P171 | 1 → 1 | evet |
| cerceve | 1 → 1 | evet |
| baglac | 1 → 1 | evet |
| birlikte | 1 → 1 | evet |

## Arz örneğinin fiilimsi yolları

Ayrı da/de için yalnızca bağlaç okuması var: True.

- `["karşıla","VERB",[["ABILITY","VERB"],["POLARITY_NEG","-"],["VN_MA","NOUN"],["POSS_3_SING","-"]],"NOUN"]` için çerçeve 0 → 1. P171 son ek koşulu 0. Rakip yollar 2.
  - `["karşı","ADJ",[["A_MAKE","VERB"],["ABILITY","VERB"],["POLARITY_NEG","-"],["VN_MA","NOUN"],["POSS_3_SING","-"]],"NOUN"]`
  - `["karşı","NOUN",[["MAKE","VERB"],["ABILITY","VERB"],["POLARITY_NEG","-"],["VN_MA","NOUN"],["POSS_3_SING","-"]],"NOUN"]`

## Kaynak kayıtları

| Grup | Bölüm | Koşul | Çift | Başlangıç desteği | Veto | Yeni veto: belirtme / iyelik / çift dışı |
|---|---|---|---:|---:|---:|---|
| prior_main | train | P171 | 187 | 13 | 1 | 0 / 0 / 0 |
| prior_main | train | cerceve | 187 | 13 | 1 | 0 / 0 / 0 |
| prior_main | train | baglac | 187 | 13 | 1 | 0 / 0 / 0 |
| prior_main | train | birlikte | 187 | 13 | 1 | 0 / 0 / 0 |
| prior_outside | train | P171 | 68 | 1 | 1 | 0 / 0 / 0 |
| prior_outside | train | cerceve | 68 | 1 | 1 | 0 / 0 / 0 |
| prior_outside | train | baglac | 68 | 1 | 1 | 0 / 0 / 0 |
| prior_outside | train | birlikte | 68 | 1 | 1 | 0 / 0 / 0 |
| prior_suspect | train | P171 | 3 | 3 | 1 | 0 / 0 / 0 |
| prior_suspect | train | cerceve | 3 | 3 | 1 | 0 / 0 / 0 |
| prior_suspect | train | baglac | 3 | 3 | 1 | 0 / 0 / 0 |
| prior_suspect | train | birlikte | 3 | 3 | 1 | 0 / 0 / 0 |
| prior_main | heldout | P171 | 26 | 0 | 0 | 0 / 0 / 0 |
| prior_main | heldout | cerceve | 26 | 0 | 0 | 0 / 0 / 0 |
| prior_main | heldout | baglac | 26 | 0 | 0 | 0 / 0 / 0 |
| prior_main | heldout | birlikte | 26 | 0 | 0 | 0 / 0 / 0 |
| prior_suspect | heldout | P171 | 1 | 1 | 0 | 0 / 0 / 0 |
| prior_suspect | heldout | cerceve | 1 | 1 | 0 | 0 / 0 / 0 |
| prior_suspect | heldout | baglac | 1 | 1 | 0 | 0 / 0 / 0 |
| prior_suspect | heldout | birlikte | 1 | 1 | 0 | 0 / 0 / 0 |
| prior_outside | heldout | P171 | 8 | 0 | 0 | 0 / 0 / 0 |
| prior_outside | heldout | cerceve | 8 | 0 | 0 | 0 / 0 / 0 |
| prior_outside | heldout | baglac | 8 | 0 | 0 | 0 / 0 / 0 |
| prior_outside | heldout | birlikte | 8 | 0 | 0 | 0 / 0 / 0 |
| clean | train | P171 | 7 | 3 | 1 | 0 / 0 / 0 |
| clean | train | cerceve | 7 | 3 | 1 | 0 / 0 / 0 |
| clean | train | baglac | 7 | 3 | 1 | 0 / 0 / 0 |
| clean | train | birlikte | 7 | 3 | 1 | 0 / 0 / 0 |
| supplement | train | P171 | 2 | 0 | 0 | 0 / 0 / 0 |
| supplement | train | cerceve | 2 | 0 | 0 | 0 / 0 / 0 |
| supplement | train | baglac | 2 | 0 | 0 | 0 / 0 / 0 |
| supplement | train | birlikte | 2 | 0 | 0 | 0 / 0 / 0 |
| attachment_control | train | P171 | 15 | 3 | 0 | 0 / 0 / 0 |
| attachment_control | train | cerceve | 15 | 3 | 0 | 0 / 0 / 0 |
| attachment_control | train | baglac | 15 | 3 | 0 | 0 / 0 / 0 |
| attachment_control | train | birlikte | 15 | 3 | 0 | 0 / 0 / 0 |
| near | train | P171 | 1 | 0 | 0 | 0 / 0 / 0 |
| near | train | cerceve | 1 | 0 | 0 | 0 / 0 / 0 |
| near | train | baglac | 1 | 0 | 0 | 0 / 0 / 0 |
| near | train | birlikte | 1 | 0 | 0 | 0 / 0 / 0 |
| near_suspect | train | P171 | 3 | 1 | 0 | 0 / 0 / 0 |
| near_suspect | train | cerceve | 3 | 1 | 0 | 0 / 0 / 0 |
| near_suspect | train | baglac | 3 | 1 | 0 | 0 / 0 / 0 |
| near_suspect | train | birlikte | 3 | 1 | 0 | 0 / 0 / 0 |

Yeni veto sütunları P171 ile eşlenmiştir. Ana P171 grubu prior_main, eski dört şüpheli referans prior_suspect, çift dışı yollar prior_outside grubundadır. clean yedi incelenmiş pozitifi ve tasarım örneğini içerir. supplement iki ek okumayı, attachment_control on beş bağlanma karşı örneğini, near ve near_suspect dört yeni yakın örneği gösterir. Gruplar ayrı yorumlanır.

## Hedefe yakın doğal karşı örnekler

| İfade | Kaynak | P171 | Çerçeve | Bağlaç | Birlikte |
|---|---|---:|---:|---:|---:|
| artan talebi karşılayabilmek | acc | 0 | 0 | 0 | 0 |
| firmanın talebi üzerine | acc | 1 | 1 | 1 | 1 |
| yabancıların talebi biraz artmış | acc | 0 | 0 | 0 | 0 |
| kuşları avlamaları da | poss | 0 | 0 | 0 | 0 |

13 yapay kontrol ayrıca doğrulandı. Her doğal çift ve dört koşulun tam yolları evidence.jsonl içindedir. Puan yalnızca varsayımsal yerel iyelik desteğidir.
