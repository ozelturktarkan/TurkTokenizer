"""Run the natural controls before the hybrid cells. No model dependency."""
import math

FIELDS = ('logits','probabilities','prediction','top_logit_ties','shape')

class ArchiveDeviation(RuntimeError):
    pass

def execute(data, archive, predict, emit, stopped, deviation):
    assert len(data)==len({x['id'] for x in data})==32
    assert len(archive)==8 and {x['id'] for x in data[:8]}==set(archive)
    accepted=0
    for index,row in enumerate(data):
        control=index<8
        assert row['phase']==('archive' if control else 'hybrid')
        if not control and accepted!=8:
            raise RuntimeError('Eight controls must pass before any hybrid')
        if stopped():raise InterruptedError('STOP')
        out=predict(row['token_ids'])
        record={k:row[k] for k in ('id','arm','cell','layout','phase','choices')}
        record.update(out,index=index)
        emit(record)
        if control:
            different=[k for k in FIELDS if record[k]!=archive[row['id']][k]]
            if different:
                deviation(row['id'],different,record,archive[row['id']])
                raise ArchiveDeviation(f"{row['id']}: archive differs in {different}")
            accepted+=1
        logits=record['logits']
        assert len(logits)==4 and all(math.isfinite(x) for x in logits)
        ties=[i for i,v in enumerate(logits) if v==max(logits)]
        assert record['prediction']==ties[0] and record['top_logit_ties']==ties
        assert record['shape']==row['shape']
    return accepted
