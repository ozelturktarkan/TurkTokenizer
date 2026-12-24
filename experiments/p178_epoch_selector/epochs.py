"""One shuffled pass over every TRAIN target per epoch, with exact path softmax."""
from array import array
import hashlib

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p176_poss_acc_refit import data, model
from experiments.p177_document_train import run as parent
from experiments.p178_epoch_selector.policy import advance
from training_controls.architecture_p21.gate_train import np
from scipy.sparse import csr_matrix
from stable_p21 import digest

BATCH = 2048
SEED = 178


class Paths:
    def __init__(self, rows, vocab, training, tick):
        cols, ptr, offsets = array("i"),array("i",[0]),[0]
        sides,targets,docs = [],[],[]
        doc_index = {}
        for row in rows:
            keys = row["keys"]
            if keys != sorted(keys):
                raise ValueError("Kanonik aday sırası değişmiş")
            gold = row["gold_key"]
            for key in keys:
                for fs in model.features(row["words"],row["index"],key):
                    for feature in fs:
                        j = vocab.setdefault(feature,len(vocab)) if training else vocab.get(feature)
                        if j is not None:
                            cols.append(j)
                ptr.append(len(cols))
            offsets.append(len(ptr)-1)
            targets.append(keys.index(gold))
            sides.append(int(model.parse(gold)[2][-1][0]==model.POSS))
            docs.append(doc_index.setdefault(row["document"],len(doc_index)) if not training else 0)
            if training and len(targets)%100000==0:
                tick("TRAIN özellikleri",rows=len(targets))
        self.x = csr_matrix((np.ones(len(cols)),np.frombuffer(cols,np.int32),np.frombuffer(ptr,np.int32)),
                            shape=(len(ptr)-1,len(vocab)))
        self.offsets = np.asarray(offsets)
        self.sizes = np.diff(self.offsets)
        self.gold = np.asarray(targets)
        self.side = np.asarray(sides)
        self.docs = np.asarray(docs)
        self.doc_count = len(doc_index) or 1

    def batch(self, indices):
        sizes = self.sizes[indices]
        starts = np.cumsum(sizes)-sizes
        physical = np.repeat(self.offsets[indices]-starts,sizes)+np.arange(sizes.sum())
        return self.x[physical], sizes, starts, starts+self.gold[indices]


def probabilities(scores,sizes,starts):
    shifted = scores-np.repeat(np.maximum.reduceat(scores,starts),sizes)
    ex = np.exp(shifted)
    sums = np.add.reduceat(ex,starts)
    return ex/np.repeat(sums,sizes), np.repeat(np.log(sums),sizes)-shifted


def measure(matrix, weights):
    sums = np.zeros((matrix.doc_count,2))
    counts = np.zeros((matrix.doc_count,2),dtype=np.int64)
    hits = np.zeros(2,dtype=np.int64)
    for lo in range(0,len(matrix.gold),BATCH):
        end = min(lo+BATCH,len(matrix.gold))
        sl = slice(lo,end)
        offset = matrix.offsets[lo]
        starts = matrix.offsets[lo:end]-offset
        sizes = matrix.sizes[sl]
        scores = matrix.x[offset:matrix.offsets[end]] @ weights
        _,loss = probabilities(scores,sizes,starts)
        targets = starts+matrix.gold[sl]
        peaks = np.repeat(np.maximum.reduceat(scores,starts),sizes)
        positions = np.arange(len(scores))
        winners = np.minimum.reduceat(np.where(scores==peaks,positions,len(scores)),starts)
        idx = matrix.docs[sl],matrix.side[sl]
        np.add.at(sums,idx,loss[targets])
        np.add.at(counts,idx,1)
        np.add.at(hits,matrix.side[sl],winners==targets)
    return sums,counts,hits


def update_weights(train,w,masses,epoch,batch_size):
    order = np.random.default_rng([SEED,epoch]).permutation(len(train.gold))
    rate = .25/np.sqrt(1+.05*(epoch-1))
    for lo in range(0,len(order),batch_size):
        indices = order[lo:lo+batch_size]
        x,sizes,starts,gold = train.batch(indices)
        residual,_ = probabilities(x @ w,sizes,starts)
        residual[gold] -= 1
        residual *= np.repeat(masses[train.side[indices]],sizes)
        w *= 1-rate*.02
        w -= rate*(x.T @ residual)/len(indices)
    return float(rate)


def state_file(folder,epoch):
    return folder/f"epoch-{epoch:06d}.npz"


def train_epochs(out,train,val,masses,identity,tick,batch_size=BATCH):
    folder = out/"checkpoints"
    folder.mkdir(exist_ok=True)
    journal = out/"epochs.json"
    history,hashes = [],{}
    weights = np.zeros(train.x.shape[1])
    anchor = None
    if journal.exists():
        saved = data.read(journal)
        if identity != saved["identity"]:
            raise ValueError("Checkpoint eğitim kimliği farklı")
        history,hashes = saved["epochs"],saved["files"]
        for n,sha in hashes.items():
            if digest(state_file(folder,int(n))) != sha:
                raise ValueError("Epoch checkpoint özeti farklı")
        with np.load(state_file(folder,len(history)),allow_pickle=False) as f:
            weights,anchor = f["weights"],f["anchor"]
    while not history or not history[-1]["stop"]:
        epoch = len(history)+1
        rate = update_weights(train,weights,masses,epoch,batch_size)
        train_sums,train_counts,_ = measure(train,weights)
        val_sums,counts,hits = measure(val,weights)
        train_loss = float((train_sums.sum(axis=0)/train_counts.sum(axis=0)).mean())
        row = advance(history,anchor,train_loss,val_sums,counts,hits)
        row["learning_rate"] = rate
        if row["loss_anchor_epoch"] == epoch:
            anchor = val_sums
        path = state_file(folder,epoch)
        # The new epoch name is not referenced until the journal commits.
        # After interruption only the uncommitted next epoch may be overwritten.
        with path.open("wb") as stream:
            np.savez(stream,weights=weights,anchor=anchor)
        old_hashes = hashes
        hashes = {**hashes,str(epoch):digest(path)}
        keep = {epoch,row["best_epoch"],row["safe_epoch"]}
        hashes = {str(n):hashes[str(n)] for n in keep}
        history.append(row)
        atomic_json(journal,dict(identity=identity,files=hashes,epochs=history))
        for n in old_hashes.keys()-hashes.keys():
            try:
                state_file(folder,int(n)).unlink(missing_ok=True)
            except PermissionError:
                print("Eski checkpoint şimdilik diskte kaldı",n,flush=True)
        tick("Epoch tamamlandı",epoch=epoch,best=row["best_epoch"],balanced_accuracy=row["balanced_accuracy"],
             correct_ACC=f"{row['correct_ACC']}/{row['total_ACC']}",correct_POSS=f"{row['correct_POSS']}/{row['total_POSS']}",
             train_loss=train_loss,validation_loss=row["validation_loss"],no_best=row["no_best"],
             risk_streak=row["risk_streak"],safe_best=row["safe_epoch"],stop=row["stop"])
    last = history[-1]
    chosen = last["safe_epoch"] if last["stop"]=="OVERFIT_3" else last["best_epoch"]
    with np.load(state_file(folder,chosen),allow_pickle=False) as f:
        return f["weights"],dict(epoch=chosen,reason=last["stop"],epochs=len(history),metrics=history[chosen-1])


def fit(out,meta,roles,preparation,tick):
    catalog = data.read(parent.CATALOG)
    vocab = {}
    train = Paths(parent.generate(parent.TRAIN,catalog),vocab,True,tick)
    rows = (r for r in parent.generate(parent.HOLD,catalog) if roles[r["document"]]=="validation")
    val = Paths(rows,vocab,False,tick)
    counts = meta["train"]["labels"]
    prior = data.read(parent.MAT/"ranker-train-prior.json")["labels"]
    sides = (model.ACC,model.POSS)
    if list(np.bincount(train.side,minlength=2)) != [counts[s] for s in sides]:
        raise ValueError("TRAIN sınıf sayımları farklı")
    from experiments.p178_epoch_selector.material import BASE
    expected = data.read(BASE/"document-roles.json")["summary"]["validation"]
    if (list(np.bincount(val.side,minlength=2)) != [expected["counts"][s] for s in sides]
        or val.doc_count!=expected["documents"]):
        raise ValueError("Epoch doğrulama belge veya sınıf sayısı farklı")
    masses = np.array([prior[s]/sum(prior.values())*sum(counts.values())/counts[s] for s in sides])
    vocab_sha = hashlib.sha256("\n".join(vocab).encode()).hexdigest()
    weights,selection = train_epochs(out,train,val,masses,dict(preparation=preparation,vocabulary=vocab_sha),tick)
    model_file = dict(code=meta["P176_model_code"],a1_contract_id=meta["A1"],
                      training_sha256=meta["material_sha256"][parent.TRAIN.name],selection=selection,
                      class_weights=dict(zip(sides,masses.tolist())),weights=dict(zip(vocab,weights.tolist())))
    atomic_json(out/"scorer.json",model_file)
    atomic_json(out/"A3-receipt.json",dict(preparation=preparation,scorer=digest(out/"scorer.json"),
                                           epochs=digest(out/"epochs.json"),selection=selection))
