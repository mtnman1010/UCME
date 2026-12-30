"""Exhaustively check all single clauses and their three renderings."""
from itertools import product
from ucme import FRAMES, LANGS, fields, keys, encode, decode, pack, render

def verify():
    count=0
    for frame in FRAMES:
        pools=[range(2,256) if role=='n' else keys(role) for role in fields(frame)]
        for args in product(*pools):
            clause=((frame,*args),)
            packet=encode(clause)
            if decode(packet)!=clause:
                raise AssertionError(clause)
            for lang in LANGS:
                text=render(clause,lang)
                if pack(text,lang)!=packet:
                    raise AssertionError((text,clause))
            count+=1
    print(count,'single clauses passed in',len(LANGS),'languages')

if __name__=='__main__':
    verify()
