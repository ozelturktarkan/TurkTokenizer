"""User-run fixed pretrained checkpoint: download stage then offline decisions."""
import json
import os
from pathlib import Path
import sys
import time
import traceback
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.p159_kev_engine.run import BASE, read, save, digest, progress, verify_preparation


def main(mode,out):
    started=time.monotonic()
    config=read(BASE/'config.json')
    tick=lambda phase,**kw: progress(out,phase,**kw)
    try:
        verify_preparation()
        if mode=='download':
            from huggingface_hub import snapshot_download,HfApi
            from kev.checkpoint import Checkpoint
            repo,rev=config['model'].split('@')
            info=HfApi().model_info(repo,revision=rev)
            if not info.sha.startswith(rev): raise ValueError('P159_MODEL_REVISION')
            tick('download_pretrained_adapter',revision=info.sha)
            adapter=Path(snapshot_download(repo,revision=info.sha,allow_patterns=['*.json','*.safetensors','*.pt','*.txt','*.jinja']))
            checkpoint=Checkpoint(str(adapter))
            meta=checkpoint.meta
            if meta.base!=config['expected_base'] or not str(meta.base_revision).startswith(config['expected_base_revision_prefix']):
                raise ValueError('P159_BACKBONE_ID')
            info_base=HfApi().model_info(meta.base,revision=meta.base_revision)
            if not info_base.sha.startswith(config['expected_base_revision_prefix']): raise ValueError('P159_BASE_REVISION')
            tick('download_pretrained_backbone',revision=info_base.sha)
            backbone=Path(snapshot_download(meta.base,revision=meta.base_revision,allow_patterns=['*.json','*.safetensors','*.txt','*.jinja','*.model']))
            if backbone.name!=info_base.sha: raise ValueError('P159_BASE_SNAPSHOT_MISMATCH')
            files={str(p.resolve()):digest(p) for folder in (adapter,backbone) for p in folder.rglob('*') if p.is_file()}
            save(BASE/'model-receipt.json',{'adapter':str(adapter),'backbone':str(backbone),
                'model_revision':info.sha,'base_revision':info_base.sha,'files_sha256':files,
                'source_commit':config['source_commit'],'download_seconds':time.monotonic()-started})
            return 0
        if mode!='evaluate': raise ValueError('P159_WORKER_MODE')
        # Launcher sets HF_HUB_OFFLINE before this process imports model libraries.
        if os.environ.get('HF_HUB_OFFLINE')!='1': raise ValueError('P159_OFFLINE_REQUIRED')
        receipt=read(BASE/'model-receipt.json')
        for name,expected in receipt['files_sha256'].items():
            if digest(Path(name))!=expected: raise ValueError('P159_MODEL_FILE_CHANGED:'+name)
        import torch
        from experiments.p159_kev_engine.engine import LocalDecisionEngine
        tick('load_local_pretrained_decision_engine')
        engine=LocalDecisionEngine(receipt['adapter'],config)
        inputs=read(ROOT/config['probe_source'])
        baseline={(r['id'],r['unit']):r for r in read(ROOT/config['baseline_source'])['rows']}
        reviewed={(r['id'],r['unit']):r for r in read(ROOT/config['review_source'])['reviewed_probes']}
        assert len(inputs)==config['expected_examples']
        outputs=[]
        for n,row in enumerate(inputs):
            uid=(row['id'],row['unit']); keys=tuple(sorted(row['keys']))
            # Gold/reference and baseline never enter the model request.
            answers={}
            for order in config['option_orders']:
                supplied=keys if order=='canonical' else keys[::-1]
                answers[order]=engine.decide(tuple(row['words']),row['index'],supplied)
            main=answers['canonical']; reverse=answers['reversed']
            entry={'id':row['id'],'unit':row['unit'],'raw':row['raw'],'text':row['text'],
                'classification':reviewed[uid]['review_classification_from_prior_evidence'],
                'source_reference':row['gold_key'],'p21_key':baseline[uid]['p21_key'],'answers':answers,
                'source_reference_match':main.get('selected_key')==row['gold_key'] if main['state']=='SCORED' else None,
                'order_flip':main['selected_key']!=reverse['selected_key'] if main['state']==reverse['state']=='SCORED' else None,
                'agent_review_only':True,'eligible_as_training_label':False}
            outputs.append(entry)
            with (out/'predictions.jsonl').open('a',encoding='utf8') as stream:
                stream.write(json.dumps(entry,ensure_ascii=False)+'\n')
            tick('predict_fixed_20_cases',done=n+1,total=len(inputs))
        clean=[r for r in outputs if r['classification']=='COMMON_NOUN_COUNTEREXAMPLE_AGENT_REVIEW']
        sel=next(r for r in outputs if r['raw']=='Selanikli')
        result={'state':'COMPLETE','scope':'REUSED_DIAGNOSTICS_PRETRAINED_SHADOW_ENGINE_NO_A2',
            'model':config['model'],'run':str(out),'units':len(outputs),'expected_model_calls':len(inputs)*2,
            'scored':sum(r['answers']['canonical']['state']=='SCORED' for r in outputs),
            'out_of_scope':sum(r['answers']['canonical']['state']=='OUT_OF_SCOPE' for r in outputs),
            'selanikli_source_match':sel['source_reference_match'],
            'counterexample_reference_matches':sum(r['source_reference_match'] is True for r in clean),
            'counterexample_denominator':len(clean),'order_flips':sum(r['order_flip'] is True for r in outputs),
            'elapsed_inference_seconds':time.monotonic()-started,
            'cuda_peak_allocated_mib':torch.cuda.max_memory_allocated()/2**20,
            'cuda_peak_reserved_mib':torch.cuda.max_memory_reserved()/2**20,
            'torch':str(torch.__version__),'gpu':torch.cuda.get_device_name(0),
            'training_run':False,'production_changed':False,'a2_fitted':False,
            'acceptance_comparison':None,'sealed_test_read':False,
            'note':'Source labels and agent reviews are not human gold. No model/prompt/threshold selection from these 20 cases.'}
        save(out/'result.json',result);save(BASE/'result.json',result)
        lines=['# P159 — Hazır karar motoru ölçümü tamamlandı','',
            f"Model: {config['model']}; eğitim yok; yalnız yerel GPU çıkarımı.",
            f"Skorlanan: {result['scored']}/{len(outputs)}; sınır dışı: {result['out_of_scope']}.",
            f"Selanikli kaynakla eşleşti: {result['selanikli_source_match']}; yedi karşı örnek: {result['counterexample_reference_matches']}/7.",
            f"Seçenek sırası değişince karar değişimi: {result['order_flips']}.",
            f"Model yükleme + çıkarım: {result['elapsed_inference_seconds']:.2f} sn; tepe GPU: {result['cuda_peak_allocated_mib']:.1f} MiB.",
            '', 'Bu 20 örnek tekrar kullanılan tanıdır, bağımsız başarı oranı değildir. Şüpheli referanslar predictions.jsonl içinde ayrı sınıflıdır.',
            'A2 eğitilmedi; kabul/yanlış kabul kazancı iddiası yok. Kararlı P21 değiştirilmedi.']
        for path in (out/'SONUC.md',BASE/'SONUC.md'): path.write_text('\n'.join(lines)+'\n',encoding='utf8')
        return 0
    except BaseException as exc:
        traceback.print_exc();tick('worker_failed',state='FAILED',error=str(exc) or repr(exc))
        return 1


if __name__=='__main__':
    raise SystemExit(main(sys.argv[1],Path(sys.argv[2])))
