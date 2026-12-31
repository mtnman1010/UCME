"""Training-text experiment: AI-written corpus against Tatoeba's CC0 sentences, for the English text model.

    python -I -X utf8 experiments/tatoeba_cc0.py DIR

DIR must hold eng_cc0.tsv.bz2, downloaded by hand from
https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences_CC0.tsv.bz2
(columns: id, language, text, date). Nothing is downloaded or written by this script.
Scores against the private real-message files, totals only. Results: proposals/007.
"""
import sys,bz2,random,time; sys.path.insert(0,'.')
from a3 import textmodel as T, wire, modelpack
D=sys.argv[1]
def load(f): return [l for l in open(f,encoding='utf8').read().splitlines() if l]
real=load('private/real_en_1_nourl.txt')+load('private/real_en_2_nourl.txt')+load('private/real_en_3_nourl.txt')
chars=sum(map(len,real)); ub=sum(len(t.encode()) for t in real)
ai=T._lines('en')
tat=[x.split('\t')[2] for x in bz2.open(D+'/eng_cc0.tsv.bz2','rt',encoding='utf8').read().splitlines()]
tat=[t for t in tat if len(t)<=100]; random.Random(1).shuffle(tat)
def take(lines,nbytes):
    out=[];n=0
    for l in lines:
        if n>=nbytes: break
        out.append(l); n+=len(l.encode())+1
    return out
alpha={chr(c) for c in range(32,127)}|set(''.join(ai))
def run(name,lines,order=4,pack=True):
    T.ORDER=order; modelpack.ORDER=order
    t0=time.time(); m=T.Model(lines,alpha|set(''.join(lines)) if False else alpha); b=0
    for t in real:
        w=wire.W(); m.encode(t,w); b+=len(w.bits)
    size=len(modelpack.pack(m)) if pack else 0
    print('%-34s order %d  train %7d B  packed %8d B  %.3f bits/char  ratio %.2f  (%.0fs)'%(name,order,sum(len(l.encode())+1 for l in lines),size,b/chars,ub*8/b,time.time()-t0),flush=True)
print('tatoeba sentences <=100 chars:',len(tat),'bytes',sum(len(t.encode())+1 for t in tat))
A=sum(len(l.encode())+1 for l in ai)
run('AI corpus',ai)
run('Tatoeba, same size',take(tat,A))
run('AI + Tatoeba same size',ai+take(tat,A))
for k in (4,16):
    run('Tatoeba x%d'%k,take(tat,A*k)); run('AI + Tatoeba x%d'%k,ai+take(tat,A*k))
run('Tatoeba all',tat); run('AI + Tatoeba all',ai+tat)
for o in (3,5):
    run('AI + Tatoeba all',ai+tat,o)
run('AI corpus',ai,3); run('AI corpus',ai,5)
