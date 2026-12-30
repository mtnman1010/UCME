"""UCME A2 experimental profile. Python 3.10+, no dependencies."""
import json,re,string
from pathlib import Path
from functools import lru_cache
R=json.loads(Path(__file__).with_name('registry.json').read_text(encoding='utf8'))
BY={entry['id']:key for key,entry in R.items()}
LANGS=('en','es','fr')
if len(BY)!=len(R): raise ValueError('duplicate ID')
def keys(kind):
    return [k for k,v in R.items() if v['kind']==kind]
def fields(key,lang=None):
    if lang is None: return tuple(R[key]['roles'])
    return tuple(name for _,name,_,_ in string.Formatter().parse(R[key][lang]) if name)
FRAMES=keys('frame')
for frame in FRAMES:
    if any(sorted(fields(frame,l))!=sorted(fields(frame)) for l in LANGS):
        raise ValueError(frame)

def validate(role,value):
    if role=='n':
        if type(value)!=int or not 2<=value<=255: raise ValueError('number outside 2..255')
    elif value not in R or R[value]['kind']!=role: raise ValueError('wrong role')
    return value

def encode(clauses):
    if not 1<=len(clauses)<=8: raise ValueError('clause count')
    out=bytearray([0xA2,len(clauses)])
    for clause in clauses:
        key,*args=clause
        if key not in FRAMES or len(args)!=len(fields(key)): raise ValueError('schema')
        out.append(R[key]['id'])
        for role,v in zip(fields(key),args):
            validate(role,v)
            out.append(v if role=='n' else R[v]['id'])
    return bytes(out)

def decode(data):
    if len(data)<2: raise ValueError('short')
    if data[0]==0xA0:
        if len(data)==2 or data[1]>=len(LANGS): raise ValueError('raw header')
        return LANGS[data[1]],data[2:].decode('utf8')
    if data[0]!=0xA2 or not 1<=data[1]<=8: raise ValueError('header')
    it=iter(data[2:]);out=[]
    try:
        for _ in range(data[1]):
            key=BY[next(it)]
            if key not in FRAMES: raise ValueError('frame expected')
            args=[]
            for role in fields(key):
                b=next(it)
                args.append(validate(role,b if role=='n' else BY[b]))
            out.append((key,*args))
    except (KeyError,StopIteration) as e: raise ValueError('unknown or truncated') from e
    if next(it,None)!=None: raise ValueError('trailing bytes')
    return tuple(out)

def render(clauses,lang):
    if lang not in LANGS: raise ValueError('language')
    encode(clauses)
    sentences=[]
    for k,*args in clauses:
        values={role:(v if role=='n' else R[v][lang]) for role,v in zip(fields(k),args)}
        sentences.append(R[k][lang].format(**values))
    return ' '.join(sentences)

@lru_cache(None)
def patterns(lang):
    rules=[]
    for key in FRAMES:
        pat=''
        for literal,role,_,_ in string.Formatter().parse(R[key][lang]):
            pat+=re.escape(literal)
            if role:
                options='[1-9][0-9]{0,2}' if role=='n' else '|'.join(re.escape(R[x][lang]) for x in keys(role))
                pat+='(?P<'+role+'>'+options+')'
        rules.append((key,re.compile(pat)))
    return rules

def parse(text,lang):
    if lang not in LANGS or not text: return None
    clauses=[]
    for sentence in re.split(r'(?<=[.?]) ',text):
        matches=[]
        for key,rule in patterns(lang):
            m=rule.fullmatch(sentence)
            if m:
                args=[]
                for role in fields(key):
                    if role=='n':
                        v=int(m[role])
                        if not 2<=v<=255: return None
                    else:
                        choices=[k for k in keys(role) if R[k][lang]==m[role]]
                        if len(choices)!=1:return None
                        v=choices[0]
                    args.append(v)
                matches.append((key,*args))
        if len(matches)!=1:return None
        clauses.append(matches[0])
        if len(clauses)>8:return None
    return tuple(clauses) if render(clauses,lang)==text else None

def pack(text,lang):
    if not text or lang not in LANGS: raise ValueError('empty or unknown language')
    raw=bytes((0xA0,LANGS.index(lang)))+text.encode('utf8')
    c=parse(text,lang)
    if c and len(encode(c))<len(raw):return encode(c)
    return raw

if __name__=='__main__':
    import sys
    if len(sys.argv)!=3: sys.exit('python ucme.py en "Please bring the map."')
    packet=pack(sys.argv[2],sys.argv[1])
    print(packet.hex(' '), len(packet),'bytes')
    obj=decode(packet)
    if packet[0]==0xA0:print('Original only',obj)
    else:
        for l in LANGS: print(l,render(obj,l))
