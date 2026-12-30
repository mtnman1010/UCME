"""Score fresh parallel text locally without printing or saving private messages."""
import sys,csv
from ucme import LANGS,pack,decode,render

def score(filename):
    totals={l:[0,0,0] for l in LANGS}
    n=disagree=0
    with open(filename,encoding='utf-8-sig',newline='') as f:
        for n,row in enumerate(csv.DictReader(f,delimiter='\t'),1):
            semantic=set()
            for lang in LANGS:
                text=row[lang]
                packet=pack(text,lang)
                obj=decode(packet)
                hit=packet[0]==0xA2
                if hit: semantic.add(packet)
                if (render(obj,lang) if hit else obj[1])!=text:
                    raise AssertionError((n,lang))
                totals[lang][0]+=hit
                totals[lang][1]+=len(text.encode())
                totals[lang][2]+=len(packet)
            if len(semantic)>1:
                disagree+=1
                print('Review mismatched meanings at record',n)
    if not n: raise ValueError('no messages')
    for lang,(hits,before,after) in totals.items():
        print(lang,f'{hits}/{n} recognized, {before} -> {after} bytes, {100*(1-after/before):.2f}% saved')
    print(disagree,'rows with conflicting semantic codes')
if __name__=='__main__':
    score(sys.argv[1])
