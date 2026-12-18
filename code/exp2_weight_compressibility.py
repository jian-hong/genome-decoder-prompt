#!/usr/bin/env python3
"""Exp 2: how compressible is a trained network checkpoint? EleutherAI pythia-70m (safetensors) and its random-init twin.
Outputs results/exp2_weights.json. Download is deleted after the run."""
import json, os, struct, lzma, zlib, time, urllib.request
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
URL="https://huggingface.co/EleutherAI/pythia-70m/resolve/main/model.safetensors"
fn=os.path.join(ROOT,"data","pythia70m.safetensors")
if not os.path.exists(fn): urllib.request.urlretrieve(URL,fn)
buf=open(fn,"rb").read()
hl=struct.unpack("<Q",buf[:8])[0]; hdr=json.loads(buf[8:8+hl]); data=buf[8+hl:]
dtypes={v["dtype"] for k,v in hdr.items() if k!="__metadata__"}
skipped=sorted(k for k,v in hdr.items() if k!="__metadata__" and v["dtype"] not in ("F32","F16","BF16"))
nparam=0; arrs=[]
for k,v in hdr.items():
    if k=="__metadata__": continue
    if v["dtype"] not in ("F32","F16","BF16"): continue   # skip U8/bool buffers (masks), not weights
    if "masked_bias" in k or k.endswith(".bias") and "attention.bias" in k: continue
    s,e=v["data_offsets"]; dt={"F32":np.float32,"F16":np.float16,"BF16":np.uint16}[v["dtype"]]
    a=np.frombuffer(data[s:e],dtype=dt); nparam+=a.size; arrs.append(a)
w=np.concatenate([a.astype(np.float32) if a.dtype!=np.uint16 else (a.astype(np.uint32)<<16).view(np.float32) for a in arrs])
res=dict(source=URL,file_bytes=len(buf),dtypes=sorted(dtypes),n_params=int(nparam),skipped_non_float_tensors=len(skipped))
def ratios(byts,label):
    t=time.time()
    r={"bytes":len(byts),"zlib9":round(len(zlib.compress(byts,9))/len(byts),4),"xz6":round(len(lzma.compress(byts,preset=6))/len(byts),4)}
    return r
# compress a fixed sample: 64 evenly spaced blocks of 65,536 consecutive parameters (4.19M params), for speed
blk=65536; starts=np.linspace(0,w.size-blk,64).astype(np.int64)
w=np.concatenate([w[s:s+blk] for s in starts]); res["compressed_sample_params"]=int(w.size)
w16=w.astype(np.float16); wbf=(w.view(np.uint32)>>16).astype(np.uint16)
res["trained_fp32"]=ratios(w.tobytes(),"fp32")
res["trained_fp16"]=ratios(w16.tobytes(),"fp16")
res["trained_bf16"]=ratios(wbf.tobytes(),"bf16")
# random init with matched per-tensor std (same shapes), as a control
rng=np.random.default_rng(42)
rnd=rng.normal(0,float(w.std()),w.size).astype(np.float32)  # same sample size, matched global std
res["random_fp16"]=ratios(rnd.astype(np.float16).tobytes(),"rand16")
# 4-bit uniform quantisation per tensor (absmax, 16 levels) -> entropy of codes
codes=[]
for a in arrs:
    f=a.astype(np.float32) if a.dtype!=np.uint16 else (a.astype(np.uint32)<<16).view(np.float32)
    mx=np.abs(f).max() or 1.0
    q=np.clip(np.round((f/mx)*7.5+7.5),0,15).astype(np.int64); codes.append(q)
c=np.concatenate(codes); p=np.bincount(c,minlength=16)/c.size; p=p[p>0]
res["int4_code_entropy_bits_per_param"]=round(float(-(p*np.log2(p)).sum()),4)
json.dump(res,open(os.path.join(ROOT,"results","exp2_weights.json"),"w"),indent=1)
print(json.dumps(res,indent=1))
os.remove(fn)
