"""Place next to engine.py; run python verify_minimax.py. Standard library only."""
from functools import lru_cache
from collections import Counter
from time import perf_counter
from statistics import median
import platform
import engine

def outcome(b):
    lines = [b[i:i+3] for i in (0,3,6)] + [b[i::3] for i in range(3)] + [(b[0],b[4],b[8]),(b[2],b[4],b[6])]
    for a,c,d in lines:
        if a and a == c == d: return a
    return 'draw' if all(b) else None

def moves(b,t):
    for i,x in enumerate(b):
        if not x: yield i,b[:i]+(t,)+b[i+1:]

def other(t): return 'O' if t=='X' else 'X'

@lru_cache(None)
def reference(b,t):
    r=outcome(b)
    if r: return 0 if r=='draw' else (1 if r==t else -1)
    return max(-reference(c,other(t)) for _,c in moves(b,t))

def verify():
    states=set()
    def visit(b,t):
        if (b,t) in states: return
        states.add((b,t))
        if not outcome(b):
            for _,c in moves(b,t): visit(c,other(t))
    visit(('',)*9,'X')
    terminal=0
    for b,t in states:
        r=outcome(b); assert engine.result(b)==r
        for ai in ('X','O'):
            assert engine.minimax(b,t,ai)==reference(b,t)*(1 if t==ai else -1)
        if r:
            terminal+=1; assert engine.best_move(b,t) is None
        else:
            inp=list(b); i=engine.best_move(inp,t); assert inp==list(b) and not b[i]
            c=b[:i]+(t,)+b[i+1:]; assert -reference(c,other(t))==reference(b,t)
    print('States:',len(states),'terminal:',terminal,'nonterminal:',len(states)-terminal,'value comparisons:',2*len(states))
    assert engine.best_move(('',)*9,'X')==4
    for ai in ('X','O'):
        counts=Counter()
        def walk(b,t):
            r=outcome(b)
            if r: counts['draw' if r=='draw' else 'win' if r==ai else 'loss']+=1; return
            for i,c in moves(b,t):
                if t!=ai or i==engine.best_move(b,ai): walk(c,other(t))
        walk(('',)*9,'X'); assert counts['loss']==0; print(ai,dict(counts))

def benchmark():
    cached=engine.minimax
    plain=cached.__wrapped__
    b=('',)*9
    print(platform.platform(),platform.python_version(),platform.machine())
    for enabled in (False,True):
        times=[]
        try:
            engine.minimax=cached if enabled else plain
            for _ in range(5):
                cached.cache_clear(); start=perf_counter(); i=engine.best_move(b,'X'); times.append((perf_counter()-start)*1000); assert i==4
            print('cache',enabled,'ms:',[round(x,3) for x in times],'median:',round(median(times),3),'cache info:',cached.cache_info())
        finally: engine.minimax=cached

if __name__=='__main__':
    verify(); benchmark()
