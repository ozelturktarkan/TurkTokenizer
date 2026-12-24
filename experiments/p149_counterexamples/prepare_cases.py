"""Authored counterexamples; linguistic drafts, never gold/training labels."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def pos(value):
    return {'pos': value}


ACC = {'pos':'NOUN','require':['CASE_ACC'],'forbid':['POSS_2_SING','POSS_3_SING','POSS_3_PLUR']}
POSS = {'pos':'NOUN','require':['POSS_3_SING'],'forbid':['CASE_ACC']}


def main():
    # family, sentence, target, allowed readings, review kind, linguistic rationale
    authored = [
        ('object','Ben kiliseleri görmek istiyorum.','kiliseleri',[ACC],'clear','Ben öznesiyle kiliseleri görmek eyleminin nesnesi olarak okunur.'),
        ('object',"Ali'nin çocukları görmek istiyorlar.",'çocukları',[POSS],'clear','Ali’nin çocukları özne; görmek eyleminin nesnesi söylenmemiş olabilir. Hemen görmek öncesi olmak belirtmeyi zorunlu kılmaz.'),
        ('object','Çocukları görmek için geldiler.','Çocukları',[ACC,POSS],'ambiguous','Çocukları görmeye geldiler veya onun çocukları bir şeyi görmek için geldiler okumaları ayrılmıyor.'),
        ('object','Onun kiliseleri çok eski.','kiliseleri',[POSS],'clear','Açık tamlayan ve ad yüklemi iyelik okumasını destekliyor.'),
        ('object','Ben arkadaşları görmek istiyorum.','arkadaşları',[ACC],'clear','Açık birinci kişi öznesi yanında arkadaşları nesne olarak okunur.'),
        ('object',"Ali'nin arkadaşları görmek için geldiler.",'arkadaşları',[POSS],'clear','Ali’nin arkadaşları özne olarak okunabilir; nesne eksiltilebilir.'),
        ('caps','BU ZORUNLU BİR KURAL.','ZORUNLU',[pos('ADJ')],'clear','Zorunlu, kuralı niteler; başlık büyük harfi özel ad kanıtı değildir.'),
        ('caps','ÖZGÜR bugün geldi.','ÖZGÜR',[pos('PROPN')],'clear','Bu taslakta Özgür kişi adı olarak kullanılıyor.'),
        ('caps','ÖZGÜR BİR TOPLUM İSTİYORUZ.','ÖZGÜR',[pos('ADJ')],'clear','Özgür toplumu niteler; aynı yüzey biçimi bağlama göre değişir.'),
        ('caps','Bu zorunlu bir kural.','zorunlu',[pos('ADJ')],'clear','Küçük harf karşılığı; anlam ve görev aynı.'),
        ('caps','Özgür bugün geldi.','Özgür',[pos('PROPN')],'clear','Kişi adının normal yazımı; büyük harfe indirgenmeyen kontrol.'),
        ('caps','ZORUNLU','ZORUNLU',[pos('ADJ'),pos('PROPN')],'ambiguous','Tek sözcüklü başlığın bağlamı yok; sıfat veya özel ad kullanımı ayrıca bilinmiyor.'),
        ('ancak','Hızı saatte ancak 20 kilometre.','ancak',[pos('ADV')],'clear','Ancak burada yalnızca/en çok anlamında sınırlayıcı.'),
        ('ancak','Koştu ancak 20 kilometrede yoruldu.','ancak',[pos('CONJ')],'clear','İki yargıyı karşıtlıkla bağlıyor; ardından sayı gelmesi ADV için yeterli değil.'),
        ('ancak','Koştu ancak üç kilometrede yoruldu.','ancak',[pos('CONJ')],'clear','Yazıyla sayı da aynı yanlış kestirmeye karşı kontrol.'),
        ('ancak','Bu iş ancak yarın biter.','ancak',[pos('ADV')],'clear','Sayı olmadan sınırlayıcı ancak kullanımı.'),
        ('ancak','Gitmek istedi ancak gelemedi.','ancak',[pos('CONJ')],'clear','Açık karşıtlık bağlacı kontrolü.'),
        ('ancak','Ancak 20 kişi geldi.','Ancak',[pos('ADV'),pos('CONJ')],'ambiguous','Önceki söylem yokken yalnızca 20 kişi veya ancak/buna karşın 20 kişi okumaları mümkün.'),
        ('together','Evlenmeden birlikte yaşadılar.','birlikte',[pos('ADV')],'clear','Birlikte eylemin nasıl yapıldığını belirtiyor; açık ile tümleyeni yok.'),
        ('together','Birlikte yaşamayı seviyoruz.','Birlikte',[pos('ADV')],'clear','Tümleyensiz birlikte, yaşamayı niteliyor.'),
        ('together','Ali ile birlikte geldik.','birlikte',[pos('ADV'),pos('ADP')],'schema','İle birlikte yapısının tek tek sözcük türleri etiketleme sözleşmesine bağlı; iki etiketi şimdilik açık tut.'),
        ('together','Onunla birlikte geldim.','birlikte',[pos('ADV'),pos('ADP')],'schema','Ekli ile ile çok sözcüklü yapı; tek etiketi zorla dayatma.'),
        ('together','Onunla dün birlikte geldik.','birlikte',[pos('ADV'),pos('ADP')],'schema','Yalnız hemen önceki sözcükte ile aramak uzaktaki tümleyeni kaçırabilir; şema farkı açık.'),
        ('together','Birlikte bugün geldik.','Birlikte',[pos('ADV')],'clear','Sözcük sırası değişmiş tümleyensiz zarf kontrolü.'),
    ]
    rows = []
    for i,(family,text,target,allowed,kind,reason) in enumerate(authored,1):
        rows.append({'id':f'p149-{i:02d}','family':family,'text':text,'target':target,
                     'allowed':allowed,'kind':kind,'reason':reason,'origin':'AGENT_AUTHORED_COUNTEREXAMPLE',
                     'eligible_as_training_label':False})
    originals = {'kiliseleri':('object',[ACC]),'ZORUNLU':('caps',[pos('ADJ')]),
                 'ancak':('ancak',[pos('ADV')]),'birlikte':('together',[pos('ADV')])}
    source = ROOT/'experiments/p148_selector/review.jsonl'
    for line in source.read_text(encoding='utf8').splitlines():
        old=json.loads(line)
        if old['raw'] not in originals:continue
        family,allowed=originals[old['raw']]
        rows.append({'id':'original-'+old['id'],'family':family,'text':old['text'],'target':old['raw'],
                     'allowed':allowed,'kind':'clear' if old['raw']!='birlikte' else 'provisional',
                     'reason':old['reason'],'origin':'REUSED_DEV_AGENT_REVIEW',
                     'cached_selected_key':old['selected_key'],'target_start':old['start'],
                     'eligible_as_training_label':False})
    assert len(rows)==28
    with (BASE/'cases.json').open('x',encoding='utf8') as stream:
        json.dump(rows,stream,ensure_ascii=False,indent=2)
    print('Hazirlandi: 24 karsi ornek + 4 eski hedef. Deney calistirilmadi.')


if __name__=='__main__':main()
