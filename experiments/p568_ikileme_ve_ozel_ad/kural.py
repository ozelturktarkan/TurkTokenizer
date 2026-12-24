"""P567 ek reddini, kaynak yanıtını veya grubunu bilmeden yeniden denetle."""
from dataclasses import dataclass
from experiments.p546_ortak_baglam.baglam import path,lower

PAIR="ikileme ve çekimli fiil"
OTHER="ikileme ve olası eylem"
HEAD="birleşik eylem ve sıfat-fiil"

@dataclass(frozen=True)
class Word:
    raw:str
    key:str|None
    keys:tuple
    ready:bool
    before:str
    route:str
    reason:str

    @property
    def p(self):
        return path(self.key) if self.ready and self.key and self.key in self.keys else None

    @property
    def form(self):
        return lower(self.raw)

    @property
    def veto(self):
        return self.before=="MORPH" and self.route=="BPE" and bool(self.p)

def finite(p):
    return bool(p and p.pos==p.end=="VERB" and any(t.startswith("TAM_") for t in p.tags)
                and any(t.startswith("AGR_") for t in p.tags))

def proper(p):
    return bool(p and p.pos==p.end=="PROPN" and any(t.startswith("CASE_") for t in p.tags))

def describe(w):
    if not w:
        return "sınır"
    if w.route!="MORPH" or not w.p:
        return "baş kabul edilmemiş"
    if len(w.keys)!=1:
        return "çok adaylı baş"
    if finite(w.p):
        return "tek çekimli fiil"
    if proper(w.p):
        return "hâl ekli özel ad"
    return "diğer tek baş"

def decision(w,left,right):
    # Sıralar en yakın komşudan başlar. İkilemenin iki parçası da aynı sağ başı görür.
    head=right[0] if right else None
    pattern=""
    def finish(note,restore=False):
        return dict(route=w.before if restore else w.route,reason=note,pattern=pattern,
                    head=head.raw if head else "",head_key=head.key if head else None,
                    head_count=len(head.keys) if head else 0,head_status=describe(head))
    if w.reason in (PAIR,OTHER):
        pattern=w.form+" "+w.form
        prev=bool(left and left[0].form==w.form)
        nxt=bool(right and right[0].form==w.form)
        if prev==nxt:
            return finish("tekil veya çoklu tekrar")
        side=left if prev else right
        twin=side[0]
        if len(side)>1 and side[1].form==w.form:
            return finish("çoklu tekrar")
        if nxt:
            head=right[1] if len(right)>1 else None
        if not (w.reason==twin.reason==PAIR and w.veto and twin.veto and
                all(v.p.pos==v.p.end=="ADJ" and not v.p.tags for v in (w,twin))):
            return finish("ortak ek ret yok")
        if describe(head)=="tek çekimli fiil":
            return finish("tek çekimli başla ikileme reddi korunuyor")
        return finish("çekimli baş tekil doğrulanmadı",True)
    if w.reason==HEAD and left:
        pattern=left[0].form+" "+w.form
        if w.veto and w.p.pos==w.p.end=="NOUN" and not w.p.tags and describe(head)=="hâl ekli özel ad":
            return finish("özel adlı başı ayrı incele",True)
        return finish("ad veya bağlaç önünde önceki karar")
    return finish("önceki karar")
