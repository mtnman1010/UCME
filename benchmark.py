"""Run from this directory. Synthetic conformance and curated challenge sets."""
import csv,random,itertools,json,os,zlib
from pathlib import Path
from ucme import *
os.chdir(Path(__file__).resolve().parent)
def check(ok):
    if not ok: raise AssertionError('test failed')
def cases():
    rng=random.Random(42)
    for frame in FRAMES:
        pools=[range(2,32) if role=='n' else keys(role) for role in fields(frame)]
        args=list(itertools.product(*pools))
        for picked in rng.sample(args,30):
            yield ((frame,*picked),)
def tests():
    for x in ['','a1','a200','a209','a2018001','a2018801','a201ff','a201882800','a2018f01','a002ff','a0ff01','a2010101']:
        try: decode(bytes.fromhex(x))
        except ValueError: pass
        else: raise AssertionError(x)
    for text in ['Yes!','a  b','x\ny','e\u0301','🐶','I will leave in 256 minutes.', 'Please bring the map. '*10]:
        check(decode(pack(text,'en'))==('en',text))
    a=pack('I will meet you at the trailhead in 15 minutes. Please bring drinking water.','en')
    check(a.hex()=='a20280010f8828')
    check(pack('I am at home.','en')!=pack('I am not at home.','en'))
    check(pack('Are you at home?','en')!=pack('I am at home.','en'))
    print('Boundary and reference checks passed')
def run():
    tests()
    rows=[]
    def record(group,num,texts,source=None):
        packets=[]
        for lang in LANGS:
            text=texts[lang]
            pkt=pack(text,lang)
            obj=decode(pkt)
            raw=text.encode()
            if pkt[0]==0xA2:
                check(render(obj,lang).encode()==raw)
                if source is not None:check(obj==source)
                for other in LANGS:check(pack(render(obj,other),other)==pkt)
            else:check(obj==(lang,text) and source is None)
            packets.append(pkt)
            rows.append(dict(group=group,id=num,lang=lang,text=text,hex=pkt.hex(' '),
                mode='semantic' if pkt[0]==0xA2 else 'raw',utf8=len(raw),ucme=len(pkt),
                zlib=len(zlib.compress(raw)),reduction_pct=round(100*(1-len(pkt)/len(raw)),2)))
        if source is not None or all(p[0]==0xA2 for p in packets):check(len(set(packets))==1)
    single=list(cases())
    for i,c in enumerate(single):record('single',i+1,{l:render(c,l) for l in LANGS},c)
    for i in range(60):
        c=single[i]+single[240+i]
        record('pair',i+1,{l:render(c,l) for l in LANGS},c)
    with open('challenge.tsv',encoding='utf8') as f:
        for i,row in enumerate(csv.DictReader(f,delimiter='\t')):record('challenge',i+1,row)
    check(len(rows)==2070)
    check(len(set((r['lang'],r['text']) for r in rows if r['group']=='single'))==1800)
    summary=[]
    for group in ['single','pair','challenge']:
        for lang in LANGS:
            sample=[r for r in rows if r['group']==group and r['lang']==lang]
            def total(k):return sum(r[k] for r in sample)
            u,v=total('utf8'),total('ucme')
            n=len(sample)
            summary.append(dict(group=group,lang=lang,n=n,semantic=sum(r['mode']=='semantic' for r in sample),
               utf8=u,ucme=v,zlib=total('zlib'),mean_utf8=round(u/n,2),mean_ucme=round(v/n,2),
               reduction_pct=round(100*(1-v/u),2),with_73B_pct=round(100*(u-v)/(u+73*n),2)))
    Path('results').mkdir(exist_ok=True)
    for name,data in [('messages',rows),('summary',summary)]:
        with open('results/'+name+'.csv','w',encoding='utf8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]))
            writer.writeheader();writer.writerows(data)
    print(Path('results/summary.csv').read_text())
if __name__=='__main__':run()
