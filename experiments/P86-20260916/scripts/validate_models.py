from model_reuse import *

def run():
 rows=read(P80/'data/task-eval.json');wires={r['id']:r['wire'] for r in read(BASE/'results/evaluation-wires.json')};assert len(wires)==400
 sem=np.frombuffer((P83/'data/semantic-u16.bin').read_bytes(),dtype='<u2');samples=[feature(unwire(bytes.fromhex(wires[r['id']])),sem)[0] for r in rows];results=[]
 for seed in [8301,8302,8303]:
  old=read(P85/'results'/f'neural-{seed}.json');assert old['ids']==[r['id'] for r in rows];assert old['labels']==[r['label'] for r in rows]
  for arm in ['fused_sum','fused_proj']:
   model=load_model(arm,seed);prob,_=predict(model,samples,list(range(400)));expected=np.array(old['probabilities'][arm+'_matched']);error=float(np.max(np.abs(prob-expected)));assert error==0,(arm,seed,error)
   cm=[[0,0],[0,0]]
   for gold,p in zip(old['labels'],prob):cm[int(gold)][int(p>=.5)]+=1
   f1=sum(2*cm[i][i]/(sum(cm[i])+cm[0][i]+cm[1][i]) for i in [0,1])/2;assert abs(f1-old['results'][arm]['matched']['metrics']['macro_f1'])<1e-12
   results.append(dict(arm=arm,seed=seed,probabilities=400,max_probability_difference=error,confusion_matrix=cm,macro_f1=f1,model_sha256=sha(P85/'models'/f'{arm}-{seed}.npz')))
 write(BASE/'results/classifier-reuse.json',dict(status='PASS',models=results,retrained=False,new_accuracy_claim=False,source='P86-produced wires; all six frozen P85 models; existing 400-comment development evaluation'))
 print('CLASSIFIER REUSE PASS',flush=True)
if __name__=='__main__':run()