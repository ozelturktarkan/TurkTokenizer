"""Readable report from completed results; does not rerun scoring or training."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def label(key):
    root, pos, events, final = json.loads(key)
    return root+' / '+pos+' / '+('+'.join(x[0] for x in events) or 'eksiz')+' → '+final


def main():
    run = Path((BASE/'LATEST_COMPLETE.txt').read_text(encoding='utf8').strip())
    receipt = read(run/'receipt.json'); comparison = read(run/'comparison.json'); c = comparison['counts']
    assert receipt['status'] == 'COMPLETE'
    reviewed = read(run/'review-comparison.json')
    names = {'selector_error':'Seçici hatası adayı', 'reference_suspect':'Referans kuşkulu',
             'annotation_convention':'Etiketleme/temsil farkı', 'context_ambiguous':'Bağlam birden fazla okumaya açık'}
    confidence = {'high':'yüksek','medium':'orta'}
    lines = ['# P148 — 20 örneğin dilsel incelemesi', '',
        'Bu kayıtlar **ajan inceleme taslağıdır**; bağımsız insan doğrulaması veya yeni altın veri değildir. '
        'Eski referanslar korunmuştur. Hiçbir inceleme kararı eğitim etiketi olarak kullanılmadı.', '',
        'Dağılım: 5 seçici hatası adayı (4 yüksek, 1 orta güven), 7 kuşkulu referans, '
        '7 etiketleme/temsil farkı, 1 bağlamsal belirsizlik. Orta güvenli birlikte örneğinde eksiltili '
        'tümleyen çözümlemesi ayrıca incelenebilir.', '',
        'Türkçe UD PRON belgesi bu/o sözcüklerini kullanıma göre PRON veya DET olarak ayırır. '
        'Bu sayfa kendisini UD v1 belgesi olarak tanımlar; bütün güncel şemalara evrensel kural diye taşınmamalıdır. '
        '[Türkçe PRON](https://universaldependencies.org/tr/pos/PRON.html), '
        '[Türkçe ADP](https://universaldependencies.org/tr/pos/ADP.html), '
        '[genel DET ve eksilti ayrımı](https://universaldependencies.org/u/pos/DET.html). '
        'Aşağıdaki cümle kararları bu kaynaklardan alınmış etiketler değil, ajan değerlendirmesidir.', '']
    for i, row in enumerate(reviewed,1):
        exp = row['experiment']
        lines.extend([f"## {i}. {row['raw']} — {names[row['category']]}", '',
            f"Kayıt: `{row['id']}`; inceleme güveni: {confidence[row['linguistic_confidence']] }.", '',
            '> '+row['text'], '',
            f"- P21 seçimi: `{label(row['selected_key'])}`",
            f"- Eski referans: `{label(row['cached_reference_key'])}`", '', row['reason'], '',
            ('P148: A3 önerisi PRON olarak düzeldi; yeni A2 kabul etmediği için fiziksel çıktı BPE. '
             'Doğru morfolojik kabul kazanımı sayılmadı.' if exp['old_key'] != exp['new_key']
             else 'P148: seçim ve kabul davranışı bu örnekte değişmedi.'), ''])
    (BASE/'INCELEME.md').write_text('\n'.join(lines),encoding='utf8')
    summary = f'''# P148 — İlk küçük seçici düzeltmesinin sonucu

**Tamamlandı; {receipt['elapsed_seconds']:.2f} saniye. P21 kararlı seçimi değişmedi.**

20 örneğin ajan incelemesinde 5 seçici hatası adayı (4 yüksek, 1 orta güven), 7 kuşkulu referans, 7 etiketleme/temsil farkı ve 1 belirsizlik ayrıldı. Bunlar yeni insan doğruluğu iddiası veya eğitim etiketi değildir. Ayrıntılar: [20 örneğin incelemesi](../../INCELEME.md).

Tek değişiklik, başka bir sözcükten sonra açık cümle sonu noktalamasıyla gelen `bu` için mevcut DET/PRON çifti içinde PRON'u öne almaktır. DET puanı PRON puanının en az 0,5 altına indirilir; PRON'un puanı yükseltilmez. `Bu kitap`, yalnız `Bu.`, tırnak, iki nokta, virgül ve korunan URL öncesindeki kesilme bu kuralın dışındadır. Kural bütün zamir/belirleyici veya ek işlevi sorunlarını çözmez. P147 vetosu bu deneyle birleştirilmedi.

| Aynı doğal DEV çalışma birimleri | P21 | P148 |
|---|---:|---:|
| Referansla uyumlu A3 seçimi | {c['p21_selected_correct']} | {c['p148_selected_correct']} |
| Referansla uyumlu morfolojik kabul | {c['p21_accepted_correct']} | {c['p148_accepted_correct']} |
| Referansla uyuşmayan morfolojik kabul | {c['p21_accepted_mismatch']} | {c['p148_accepted_mismatch']} |
| Referansı belirsiz kabul | {c['p21_accepted_unknown']} | {c['p148_accepted_unknown']} |
| Toplam morfolojik kabul | {c['p21_accepted']} | {c['p148_accepted']} |

Payda {c['units']} çalışma birimi; eski kaynak sözcük paydalarıyla karıştırılmamalı. Yalnız bir A3 önerisi değişti; başka kabul değişikliği çıkmadı. `Vergi dairesi denetimiyle ilgili olay bu ...` örneğinde DET yerine PRON seçildi; A2 kabul etmedi ve BPE'ye döndü. **Doğru kabul sayısı artmadı.** Diğer dört seçici hatası adayı bu sürümde çözülmedi. Yeni kuralın doğru olabileceğini düşündüğümüz örneği kabul ettirmek için eşik düşürülmedi.

Yeni A3 kimliğine bağlı A2 yeniden fit edildi: aynı CALIB, aynı 24 fit /17 eşik belgesi, aynı etiketler, aynı sabit düzenlileştirme ve eşik seçme yöntemi. Eşik {receipt['threshold']}. CALIB'de kapsam içine giren 8 örneğin hiçbiri puan değişimi gerektirmedi; bu nedenle **yeni puan değişiklikleri için doğrudan CALIB desteği yok**. Yeniden fit işlemi yapılmış olması bu destek eksikliğini kapatmaz. DEV'de 4 kapsam içi örnekten yalnız biri değişti. DEV tasarımda kullanıldı; bağımsız test veya genel başarı oranı iddiası yok.

15 pozitif/negatif çalışma zamanı örneği, eski A2'nin yeni A3 ile eşleştirilmesini reddetme, mevcut kanonik aday içinde kalma ve kayıpsız geri çözüm denetlendi. P21'in 166 kilitli dosyası başlangıç/bitişte eşleşti. Eski referanslar değiştirilmedi; kapalı TEST ve 84 metin kullanılmadı. GPU, API veya büyük model eğitimi yok; yalnız küçük A2 lojistik fit işlemi var.

Bu koşu tamamlandı; yeniden başlatmak gerekmez. `receipt.json` kaynak/model kimliklerini, `comparison.json` kabul değişikliklerini, `review-comparison.json` 20 örneğin sonuçlarını saklar. Sonraki iş, kalan dört hata adayını gerçek karşı örneklerle daraltmaktır; yalnız bu cümleleri ezberleyen sözcük değiştirme kuralları eklenmedi.
'''
    (run/'SONUC.md').write_text(summary,encoding='utf8')
    (BASE/'SONUC.md').write_text(summary.replace('../../INCELEME.md','INCELEME.md'),encoding='utf8')
    print('Rapor:',run/'SONUC.md')


if __name__ == '__main__':
    main()
