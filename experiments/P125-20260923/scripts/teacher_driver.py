from common import *
from teacher_features import TeacherFeatures,fit_schema
from collections import Counter
import time

def main():
 rows=read(BASE/'data/train.json');counts=Counter();started=time.perf_counter()
 with TeacherFeatures()as teacher,(BASE/'data/teacher.jsonl').open('x',encoding='utf8')as f:
  for i,r in enumerate(rows):
   assert r['split']=='train'
   words=teacher.collect(r['text'])
   for w in words:counts.update(w['features'])
   f.write(json.dumps(dict(id=r['id'],text_sha256=hashlib.sha256(r['text'].encode()).hexdigest(),words=words),ensure_ascii=False)+'\n')
   if (i+1)%25==0:f.flush();log(f'TEACHER {i+1}/{len(rows)} accepted={teacher.accepted_words} seconds={time.perf_counter()-started:.1f}')
  n=teacher.accepted_words;seconds=teacher.seconds
 schema=fit_schema([{'features':[feature]}for feature in counts]);schema['counts']=dict(sorted(counts.items()))
 write(BASE/'data/teacher-schema.json',schema)
 write(BASE/'data/teacher-summary.json',dict(status='PASS',documents=len(rows),accepted_words=n,seconds=seconds,wall_seconds=time.perf_counter()-started,feature_dimension=schema['dimension'],teacher='P119 frozen native; label targets only',training_only=True))
if __name__=='__main__':main()
