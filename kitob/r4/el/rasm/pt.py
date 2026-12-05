import numpy as np
def vinterp(A,r0,r1,c0,c1,k=3,seed=0):
    # rows r0..r1 (exclusive) replaced by per-column linear interp between bands above/below
    top=A[r0-k:r0,c0:c1].mean(0);bot=A[r1:r1+k,c0:c1].mean(0)
    t=np.linspace(0,1,r1-r0+2)[1:-1][:,None,None]
    rng=np.random.default_rng(seed)
    A[r0:r1,c0:c1]=top*(1-t)+bot*t+rng.normal(0,1.2,(r1-r0,c1-c0,1))
def hinterp(A,r0,r1,c0,c1,k=3,seed=0):
    l=A[r0:r1,c0-k:c0].mean(1);r=A[r0:r1,c1:c1+k].mean(1)
    t=np.linspace(0,1,c1-c0+2)[1:-1][None,:,None]
    rng=np.random.default_rng(seed)
    A[r0:r1,c0:c1]=l[:,None]*(1-t)+r[:,None]*t+rng.normal(0,1.2,(r1-r0,c1-c0,1))
