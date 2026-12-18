#!/usr/bin/env python3
"""Exp 1: how compressible is real human DNA? hg38 chr21 (UCSC), measured on this laptop-class box.
Outputs results/exp1_dna.json. Raw download is deleted after the run to save disk."""
import gzip, bz2, lzma, json, os, time, urllib.request, zlib
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
URL="https://hgdownload.soe.ucsc.edu/goldenPath/hg38/chromosomes/chr21.fa.gz"
fn=os.path.join(ROOT,"data","chr21.fa.gz")
if not os.path.exists(fn): urllib.request.urlretrieve(URL,fn)
raw=gzip.open(fn,"rt").read().split("\n",1)[1].replace("\n","")
total=len(raw)
lower=sum(1 for c in raw if c in "acgt")
seq=raw.upper()
acgt="".join(c for c in seq if c in "ACGT")
n=len(acgt)
res=dict(source=URL,total_len=total,acgt_len=n,n_fraction=round(1-n/total,4),softmasked_repeat_fraction_of_acgt=round(lower/n,4))
b=acgt.encode()
t=time.time()
res["gzip9_bpb"]=round(len(zlib.compress(b,9))*8/n,4)
res["bzip2_9_bpb"]=round(len(bz2.compress(b,9))*8/n,4)
res["xz9e_bpb"]=round(len(lzma.compress(b,preset=9|lzma.PRESET_EXTREME))*8/n,4)
# order-k Markov, train first half, test second half, additive (KT 1/2) smoothing
m={"A":0,"C":1,"G":2,"T":3}
x=np.frombuffer(b,dtype=np.uint8); lut=np.zeros(256,dtype=np.uint8); 
for c,v in m.items(): lut[ord(c)]=v
x=lut[x].astype(np.int64)
half=n//2
markov={}
for k in [0,1,2,4,6,8,10,11,12]:
    # context index for position i uses x[i-k:i]
    if k==0:
        ctx=np.zeros(n,dtype=np.int64)
    else:
        ctx=np.zeros(n,dtype=np.int64)
        for j in range(1,k+1):
            ctx[k:]=ctx[k:]*4+x[k-j:n-j]
    idx=ctx*4+x
    tr=idx[k:half]; te=idx[half:]
    cnt=np.bincount(tr,minlength=4**(k+1)).astype(np.float64).reshape(-1,4)
    p=(cnt+0.5)/(cnt.sum(1,keepdims=True)+2.0)
    te_ctx=te//4; te_sym=te%4
    bits=-np.log2(p[te_ctx,te_sym])
    markov[k]=round(float(bits.mean()),4)
    del cnt,p,bits
res["markov_crossentropy_bpb_test_half"]=markov
res["best_markov_k"]=min(markov,key=markov.get)
res["seconds"]=round(time.time()-t,1)
json.dump(res,open(os.path.join(ROOT,"results","exp1_dna.json"),"w"),indent=1)
print(json.dumps(res,indent=1))
os.remove(fn)
