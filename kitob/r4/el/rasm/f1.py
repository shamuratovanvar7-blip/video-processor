import numpy as np,sys
D='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/fx/'
sys.path.insert(0,D);from lib2 import *
from scipy import ndimage as ndi
for x in (194,195):
    A=np.load(D+f'o{x}.npy').astype(float);h,w,_=A.shape
    # pink: mirror x-> 387-x
    A[78:175,327:378]=A[78:175,10:61][:,::-1]
    L=rrect_mask(h,w,26,91,361,700,11,pad=0.6)
    U=np.zeros((h,w),bool);U[50:186,296:420]=True;U&=~L
    bgfill(A,U,seed=x,excl=ndi.binary_dilation(L,iterations=3))
    # blue: mirror x-> 2045-x
    A[78:160,845:896]=A[78:160,1149:1200][:,::-1]
    L=rrect_mask(h,w,855,91,1190,700,11,pad=0.6)
    U=np.zeros((h,w),bool);U[36:160,776:896]=True;U&=~L
    bgfill(A,U,seed=x+1,excl=ndi.binary_dilation(L,iterations=3),deg=1,pad=40)
    A[84:101,296:345]=A[84:101,120:169]
    np.save(D+f'w{x}.npy',A)
