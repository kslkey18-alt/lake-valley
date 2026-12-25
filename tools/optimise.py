import numpy as np, numba as nb
@nb.njit(cache=True)
def vcache(F,nv,cs=24):
    """Forsyth-style reorder for the post-transform cache"""
    nt=len(F); val=np.zeros(nv,nb.int64)
    for t in range(nt):
        for k in range(3): val[F[t,k]]+=1
    off=np.zeros(nv+1,nb.int64)
    for i in range(nv): off[i+1]=off[i]+val[i]
    adj=np.zeros(off[nv],nb.int64); fill=off[:-1].copy()
    for t in range(nt):
        for k in range(3): v=F[t,k]; adj[fill[v]]=t; fill[v]+=1
    pos=np.full(nv,-1); live=val.copy(); done=np.zeros(nt,nb.boolean); out=np.zeros((nt,3),nb.int64); cache=[nb.int64(-1)]*0
    def dummy(): return 0
    ptr=0; cur=0
    for n in range(nt):
        best=-1;bs=-1.0
        for v in cache:
            for q in range(off[v],off[v+1]):
                t=adj[q]
                if done[t]: continue
                s=0.0
                for k in range(3):
                    w=F[t,k]; p=pos[w]
                    if p>=0: s+= 0.75 if p<3 else (1-(p-3)/(cs-3.0))**1.5
                    s+=2.0/np.sqrt(live[w])
                if s>bs: bs=s;best=t
        if best<0:
            while done[ptr]: ptr+=1
            best=ptr
        done[best]=True; out[n]=F[best]
        for k in range(3):
            v=F[best,k]; live[v]-=1
            if v in cache: cache.remove(v)
            cache.insert(0,v)
        while len(cache)>cs: pos[cache.pop()]=-1
        for i in range(len(cache)): pos[cache[i]]=i
    return out
def optimise(m):
    F=vcache(np.asarray(m['f'],np.int64),len(m['v'])); u,i=np.unique(F.ravel(),return_index=True); order=u[np.argsort(i)]; re=np.full(len(m['v']),-1); re[order]=np.arange(len(order)); return {**{k:m[k][order] for k in m if k!='f'},'f':re[F]}
