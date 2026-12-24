"""P601'in saf bağlam kurallarından doğrudan Rust kaynak kodu üretir.

Yalnız hazırlık için. Kural dosyalarını içe aktarmaz, deney veya model çalıştırmaz.
Tanımsız ad, yeni sözdizimi veya bilinmeyen çağrı aktarımı keser.
"""
import ast as A
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
PARTS = ("inspect views word context parallel require_both proposal_trace partition "
         "neighbors project across sentence").split()
METHODS = set(("get items keys values setdefault add append pop copy update index "
               "startswith endswith isdecimal isalpha isdigit istitle isupper islower "
               "possible has starts lower lstrip strip rsplit replace findall search split").split())
BUILTINS = set("list tuple set int bool str iter range len enumerate zip sum next max min".split())


def source(i, file):
    path = next(EXP.glob(f"p{i}_*/{file}.py"))
    return A.parse(path.read_text("utf-8-sig")).body


def quoted(s):
    return re.sub(r"\\u([0-9a-f]{4})",r"\\u{\1}",json.dumps(s,ensure_ascii=False))


def ident(t):
    return type(t).__name__


def parameters(f):
    a = f.args
    assert not (a.vararg or a.kwarg or a.posonlyargs)
    return [x.arg for x in a.args+a.kwonlyargs], (
        [None]*(len(a.args)-len(a.defaults))+a.defaults+a.kw_defaults)


def names(x):
    if isinstance(x,A.Name):
        yield x.id
    elif isinstance(x,(A.Tuple,A.List)):
        for t in x.elts:
            yield from names(t)


def unroll(f):
    # P590–594 döngüsünün modül bağlarını derlemede sabitle.
    out = []
    for node in f.body:
        if isinstance(node,A.FunctionDef):
            assert node.name=="step"
        elif isinstance(node,A.For):
            assert A.unparse(node.target)=="(name, module)"
            for pair in node.iter.elts:
                stage,mod=pair.elts
                assert stage.value.lower()==mod.id
                for st in node.body:
                    txt=A.unparse(st).replace("module.",mod.id+".")
                    txt=re.sub(r"\bname\b",repr(stage.value),txt)
                    out.extend(A.parse(txt).body)
        else:
            out.append(node)
    f.body=out


class Compiler:
    def __init__(self):
        self.symbols={}
        self.funcs={}
        self.const={}
        self.calls=[]
        self.built={}
        self.modules={}
        self.stages=[]
        for i in (570,*range(574,598),601):
            for kind in (["zincir"] if i==601 else ["kural","izler","hazirla"]):
                m=kind[0]+str(i)
                table=self.symbols[m]={}
                for x in source(i,kind):
                    if isinstance(x,A.ImportFrom):
                        s=x.module or ""
                        match=re.match(r"experiments\.p(\d+)_",s)
                        if not x.level and not match:
                            continue
                        j=int(match[1]) if match else i
                        for item in x.names:
                            t=item.asname or item.name
                            if item.name=="izler":
                                self.modules[m,t]="i"+str(j)
                            elif s.split(".")[-1] in ("kural","izler","hazirla","baglam"):
                                table[t]=(s.split(".")[-1][0]+str(j),item.name)
                    if isinstance(x,A.Assign):
                        if kind=="hazirla" and A.unparse(x.targets[0])!="ARMS":continue
                        if kind=="izler" and A.unparse(x.targets[0])!="STOP":continue
                        if kind=="zincir":continue
                        assert len(x.targets)==1
                        left=x.targets[0]
                        vals=x.value.elts if isinstance(left,A.Tuple) else [x.value]
                        for key,val in zip(names(left),vals,strict=True):
                            if isinstance(val,A.Call):
                                assert A.unparse(val.func)=="re.compile" and key in ("BOUNDARY","WORDS","OPEN","ABL_END")
                                val=A.Constant(key)
                            self.const[m,key]=val
                    if isinstance(x,A.FunctionDef) and (kind=="kural" or
                       (kind=="izler" and x.name in PARTS) or (kind=="zincir" and x.name in ("select","first","merge"))):
                        if x.name=="select":unroll(x)
                        self.funcs[m,x.name]=x
        self.const["i578","MORPH_KINDS"]=A.parse("('WORD','ABBREVIATION')",mode="eval").body

    def lookup(self,m,key):
        for _ in range(32):
            if (m,key) in self.funcs or (m,key) in self.const:
                break
            if key not in self.symbols.get(m,{}):break
            m,key=self.symbols[m][key]
        return m,key

    def generate(self):
        self.calls=[("z601","select")]
        while self.calls:
            m,k=self.calls.pop(0)
            if (m,k) in self.built:continue
            self.m=m
            self.locals=set()
            self.closures={}
            f=self.funcs[m,k]
            try:
                self.built[m,k]=self.function(f)
            except Exception:
                print(m,k,f.lineno)
                raise
        assert len(self.stages)==len(set(self.stages))==21
        return ("// P601 · cevir.py tarafından üretilmiştir. Her işlevin kaynak satırı belirtilir.\n"
                "#![allow(unused_assignments,unused_variables,unused_mut,unreachable_code,non_snake_case,unused_parens)]\n"
                "use super::*;\n"+'\n'.join(self.built.values()))

    def function(self,f,nested=False):
        args,defs=parameters(f)
        saves=self.locals.copy(),self.closures.copy()
        local=set(args)
        def collected(st):
            if isinstance(st,A.FunctionDef):
                self.closures[st.name]=st
                return
            if isinstance(st,A.Assign):
                for t in st.targets:local.update(names(t))
            if isinstance(st,A.For):local.update(names(st.target))
            for sub in A.iter_child_nodes(st):
                if isinstance(sub,A.stmt):collected(sub)
        for st in f.body:collected(st)
        self.locals.update(local)
        head=(f"let f_{f.name}=|args:Vec<D>|->D {{" if nested else
              f"// {self.m} L{f.lineno}\n#[inline(never)]\npub(super) fn {self.m}_{f.name}(env:&Frame,args:Vec<D>)->D {{")
        arity=sum(d is None for d in defs)
        lines=[head,f'assert!(({arity}..={len(args)}).contains(&args.len()));']
        for j,(key,v) in enumerate(zip(args,defs)):
            init=f"args[{j}].clone()" if v is None else f"args.get({j}).cloned().unwrap_or_else(|| {self.e(v)})"
            lines.append(f"let mut v_{key}={init};")
        for key in sorted(local-set(args)):
            lines.append(f"let mut v_{key}=D::Nil;")
        lines.extend(self.stmt(st) for st in f.body)
        lines.append("D::Nil }"+(";" if nested else "\n"))
        self.locals,self.closures=saves
        return "\n".join(lines)

    def bind(self,t,v,declare=False,slot='parts'):
        if isinstance(t,A.Name):
            return ("let " if declare else "")+f"v_{t.id}={v};"
        if isinstance(t,A.Subscript):
            return f"{self.e(t.value)}.put({self.e(t.slice)},{v});"
        if isinstance(t,(A.Tuple,A.List)):
            code=f"let {slot}={v}.iter();assert_eq!({slot}.len(),{len(t.elts)});"
            return code+''.join(self.bind(z,f"{slot}[{j}].clone()",declare,slot+"_"+str(j)) for j,z in enumerate(t.elts))
        raise ValueError(A.dump(t))

    def stmt(self,x):
        e=self.e
        def block(body):return "{\n"+"\n".join(self.stmt(z) for z in body)+"\n}"
        if isinstance(x,A.FunctionDef):return self.function(x,True)
        if isinstance(x,A.Assign):
            if self.m=="z601" and A.unparse(x.targets[0])=="changes":
                return "v_changes=env.changes.clone();"
            if isinstance(x.value,A.Lambda):
                assert A.unparse(x.targets[0])=="nominal"
                f=A.parse("def nominal(w):return "+A.unparse(x.value.body)).body[0]
                self.closures["nominal"]=f
                return self.function(f,True)
            if isinstance(x.value,A.Call) and A.unparse(x.value.func)=="step":
                return "v_current="+e(x.value)+";"+self.bind(x.targets[0],"v_current.clone()")
            return "{let tmp="+e(x.value)+";"+''.join(self.bind(t,"tmp.clone()") for t in x.targets)+"}"
        if isinstance(x,A.AugAssign):
            assert isinstance(x.op,A.Add)
            return self.bind(x.target,e(x.target)+".plus("+e(x.value)+")")
        if isinstance(x,A.Expr):
            if isinstance(x.value,A.Constant):return ""
            if isinstance(x.value,A.Call) and A.unparse(x.value.func)=="require":
                a,b=x.value.args
                return 'assert!('+self.test(a)+',"{} {}","'+self.m+' L'+str(x.lineno)+'",'+e(b)+'.txt());'
            if isinstance(x.value,A.Call) and A.unparse(x.value.func)=="step":
                return "v_current="+e(x.value)+";"
            return e(x.value)+";"
        if isinstance(x,A.Return):return "return "+e(x.value)+";"
        if isinstance(x,A.If):
            return "if "+self.test(x.test)+block(x.body)+("else"+block(x.orelse) if x.orelse else "")
        if isinstance(x,A.While):
            assert not x.orelse
            return "while "+self.test(x.test)+block(x.body)
        if isinstance(x,A.For):
            assert not x.orelse
            return f"for row in {e(x.iter)}.iter(){{"+self.bind(x.target,"row")+block(x.body)+"}"
        if isinstance(x,A.Continue):return "continue;"
        if isinstance(x,A.Break):return "break;"
        if isinstance(x,A.Raise):return 'panic!("P570 aday çifti");'
        raise ValueError(A.dump(x))

    def vector(self,items):
        if any(isinstance(a,A.Starred) for a in items):
            return "{let mut flat=Vec::new();"+''.join(("flat.extend("+self.e(a.value)+".iter());" if isinstance(a,A.Starred) else "flat.push("+self.e(a)+");") for a in items)+"flat}"
        return "vec!["+",".join(self.e(a) for a in items)+"]"

    def comprehension(self,x,check=None):
        outer=self.locals.copy()
        e=self.e
        start="";end=""
        for g in x.generators:
            start+="for item in "+e(g.iter)+".iter(){"+self.bind(g.target,"item",True)
            self.locals.update(names(g.target))
            end+="}"
            for test in g.ifs:start+="if !("+self.test(test)+"){continue;}"
        if check:
            want="true" if check=="any" else "false"
            expr="({let mut found="+("false" if check=="any" else "true")+";'search:loop{"+start
            expr+="if "+self.test(x.elt)+"=="+want+"{found="+want+";break 'search;}"+end+"break;}found})"
        else:
            ismap=isinstance(x,A.DictComp)
            constructor="dict" if ismap else "unique" if isinstance(x,A.SetComp) else "seq"
            elt="("+e(x.key)+","+e(x.value)+")" if ismap else e(x.elt)
            expr="({let mut buf=Vec::new();"+start+"buf.push("+elt+");"+end+constructor+"(buf)})"
        self.locals=outer
        return expr

    def test(self,x):
        if isinstance(x,A.BoolOp):
            return "("+("&&" if isinstance(x.op,A.And) else "||").join(self.test(a) for a in x.values)+")"
        if isinstance(x,A.UnaryOp) and isinstance(x.op,A.Not):return "!("+self.test(x.operand)+")"
        if isinstance(x,A.Compare):
            l=self.e(x.left);parts=[]
            for op,b in zip(x.ops,x.comparators):
                r=self.e(b)
                parts.append(f"{l}.cmp_to({quoted(ident(op))},&{r})")
                l=r
            return "("+ "&&".join(parts)+")"
        return "("+self.e(x)+").yes()"

    def e(self,x):
        e=self.e
        if x is None:return "D::Nil"
        if isinstance(x,A.Name):
            if x.id in self.locals:return "v_"+x.id+".clone()"
            m,k=self.lookup(self.m,x.id)
            assert (m,k) in self.const,(self.m,x.id,m,k)
            prev=self.m,self.locals
            self.m,self.locals=m,set()
            out=e(self.const[m,k])
            self.m,self.locals=prev
            return out
        if isinstance(x,A.Constant):
            if x.value is None:return "D::Nil"
            if isinstance(x.value,str):return f"ds({quoted(x.value)})"
            if isinstance(x.value,bool):return "db("+str(x.value).lower()+")"
            assert isinstance(x.value,int)
            return f"di({x.value})"
        if isinstance(x,(A.List,A.Tuple,A.Set)):
            return ("unique(" if isinstance(x,A.Set) else "seq(")+self.vector(x.elts)+")"
        if isinstance(x,A.Dict):
            return "dict(vec!["+",".join("("+e(k)+","+e(v)+")"for k,v in zip(x.keys,x.values))+"])"
        if isinstance(x,(A.ListComp,A.SetComp,A.GeneratorExp,A.DictComp)):return self.comprehension(x)
        if isinstance(x,A.Attribute):return e(x.value)+".field("+quoted(x.attr)+")"
        if isinstance(x,A.Subscript):
            if isinstance(x.slice,A.Slice):
                assert not x.slice.step
                return e(x.value)+".cut("+e(x.slice.lower)+","+e(x.slice.upper)+")"
            return e(x.value)+".at("+e(x.slice)+")"
        if isinstance(x,A.IfExp):return "(if "+self.test(x.test)+"{"+e(x.body)+"}else{"+e(x.orelse)+"})"
        if isinstance(x,A.BoolOp):
            rest=e(x.values[-1])
            for z in reversed(x.values[:-1]):
                rest="({let lhs="+e(z)+";if "+("!" if isinstance(x.op,A.And) else "")+"lhs.yes(){lhs}else{"+rest+"}})"
            return rest
        if isinstance(x,A.Compare) or (isinstance(x,A.UnaryOp) and isinstance(x.op,A.Not)):return "db("+self.test(x)+")"
        if isinstance(x,A.UnaryOp) and isinstance(x.op,A.USub):return "di(-"+e(x.operand)+".num())"
        if isinstance(x,A.BinOp):
            return e(x.left)+"."+{A.Add:"plus",A.Sub:"minus",A.Mult:"times"}[type(x.op)]+"("+e(x.right)+")"
        if isinstance(x,A.Call):return self.call(x)
        raise ValueError(A.dump(x))

    def call(self,x):
        name=A.unparse(x.func)
        e=self.e
        args=list(x.args)
        kw={v.arg:v.value for v in x.keywords}
        keyvals=[(None,v) for v in args]+[(v.arg,v.value) for v in x.keywords]
        def pairs():
            return 'vec!['+','.join("("+e(A.Constant(k))+","+e(v)+")"for k,v in keyvals)+']'
        if name=="dict":return "dict("+pairs()+")"
        if name in ("any","all"):
            assert isinstance(args[0],A.GeneratorExp)
            return "db("+self.comprehension(args[0],name)+")"
        if name=="prepare_text":return "env.plan.clone()"
        if name=="snapshot":return e(args[0])+".snapshot()"
        if name=="step":
            self.stages.append(args[0].value)
            return "env.record(&v_current,"+e(args[0])+","+e(args[1])+")"
        if name=="physical.candidate":return "env.single("+e(args[1])+","+e(args[2])+")"
        if name=="physical.codec.decode":return "env.decode.at("+e(args[0])+")"
        if name=="enumerate_paths":return 'env.pool.at('+e(args[1])+'.field("start"))'
        if name=="representatives":return 'env.reps.at('+e(args[3])+'.field("start"))'
        if name in ("Word","Cue"):
            assert not kw
            return 'env.word('+self.vector(args)+','+str(self.m in ("k597","i597")).lower()+')'
        if name in ("lower","path","parse"):
            return f"env.{name}("+e(args[0])+")"
        if name=="sorted":
            mode={"":"normal","int":"num","lambda x: -x['score']":"score"}[A.unparse(kw["key"])if kw else ""]
            return e(args[0])+".ordered("+quoted(mode)+")"
        if name in BUILTINS:
            if name=="zip":
                strict=kw.pop("strict",A.Constant(False)).value
                if strict:name="strict_zip"
            if name=="max" and "default" in kw:
                args.append(kw.pop("default"));name="max_default"
            assert not kw
            return "builtin("+quoted(name)+","+self.vector(args)+")"
        if isinstance(x.func,A.Attribute):
            parent=x.func.value
            att=x.func.attr
            if (self.m,A.unparse(parent))in self.modules:
                m,k=self.lookup(self.modules[self.m,A.unparse(parent)],att)
            elif att=="sort":
                assert A.unparse(kw["key"])=="lambda x: (-x['grade'], x['key'])"
                return e(parent)+".rank()"
            elif att=="update":
                return e(parent)+".extend_by("+pairs()+")"
            else:
                assert att in METHODS and not kw,name
                return e(parent)+".method("+quoted(att)+","+self.vector(args)+")"
        else:
            m,k=self.lookup(self.m,name)
        closure=name in self.closures
        if not closure:
            assert (m,k) in self.funcs,(self.m,name,m,k)
            self.calls.append((m,k))
        f=self.closures[name] if closure else self.funcs[m,k]
        params,defs=parameters(f)
        if kw:
            assert not any(isinstance(a,A.Starred)for a in args)
            for j in range(len(args),len(params)):
                args.append(kw.pop(params[j],defs[j]))
                assert args[-1] is not None
            assert not kw
        if not any(isinstance(a,A.Starred)for a in args):
            assert sum(d is None for d in defs)<=len(args)<=len(params),(self.m,name,A.unparse(x))
        return (f"f_{name}(" if closure else f"{m}_{k}(env,")+self.vector(args)+")"


def build():
    compiler=Compiler()
    code=compiler.generate()
    return code,compiler.stages


if __name__=="__main__":
    code,order=build()
    print(len(code),order)
    (HERE/"rust"/"context_rules.rs").write_text(code,encoding="utf8",newline="\n")
