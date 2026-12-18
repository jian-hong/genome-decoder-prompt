#!/usr/bin/env python3
"""Every number in the paper comes from here. Inputs are cited constants (key -> bib key) plus our two measurements.
Writes results/summary.json, results/*.csv (for cgh table) and figures/fig*.pdf|png."""
import json, math, os, sys, csv
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path.insert(0, "/workspace/research/_pipeline")
from rp.plotstyle import use, PALETTE, GREY, COL_W, HALF_W, panel_label, savefig
import matplotlib.pyplot as plt
E1=json.load(open(f"{ROOT}/results/exp1_dna.json")); E2=json.load(open(f"{ROOT}/results/exp2_weights.json"))

# ---- cited inputs -------------------------------------------------------
C = dict(
 genome_bp=3.055e9,            # nurk2022: T2T-CHM13, 3.055 Gbp haploid
 constrained_frac=0.082, constrained_lo=0.071, constrained_hi=0.092,   # rands2014
 refree_genome_MB=580,         # silva2020: ~3 GB genome -> ~580 MB reference-free
 referential_MB=4,             # christley2009 / silva2020: ~4 MB relative to a reference
 neurons=86.1e9,               # azevedo2009
 synapses_neocortex=0.15e15,   # pakkenberg2003
 bits_per_synapse=4.7,         # bartol2015 (26 distinguishable strengths)
 zador_bits=3.7e15,            # zador2019 (1e14 synapses x 37 bits)
 brain_W=20, graymatter_W=3,   # balasubramanian2021
 brain_expressed_frac=0.84,    # hawrylycz2012: 84% of 29,412 transcripts expressed in >=1 structure
 worm_genome_bits=2e8, worm_matrix_bits=9e4,   # shuvaev2024
 h100_W=700,                   # Llama 3.1 model card (TDP 700 W)
 llama31_405b_gpu_h=30.84e6, llama31_total_gpu_h=39.3e6,   # Llama 3.1 model card
 bits_per_param_knowledge=2.0, # allenzhu2024
 bits_per_param_capacity=3.6,  # morris2025
)
MODELS=[ # name, params, bib
 ("Pythia-70M (measured here)", float(E2["n_params"]), "own"),
 ("Llama 2 7B", 7e9, "touvron2023"),
 ("Llama 2 70B", 70e9, "touvron2023"),
 ("GPT-3", 175e9, "brown2020"),
 ("Llama 3.1 405B", 405e9, "dubey2024"),
 ("DeepSeek-V3 (total)", 671e9, "deepseek2024"),
]
S={}
g_raw=2*C["genome_bp"]; S["genome_raw_bits"]=g_raw; S["genome_raw_MB"]=g_raw/8/1e6
S["genome_xz_bits"]=E1["xz9e_bpb"]*C["genome_bp"]; S["genome_xz_MB"]=S["genome_xz_bits"]/8/1e6
S["genome_markov_bits"]=E1["markov_crossentropy_bpb_test_half"][str(E1["best_markov_k"])]*C["genome_bp"]
S["genome_refree_bits"]=C["refree_genome_MB"]*8e6
S["genome_constrained_bits"]=C["constrained_frac"]*g_raw
S["genome_constrained_MB"]=S["genome_constrained_bits"]/8/1e6
S["genome_constrained_MB_lo"]=C["constrained_lo"]*g_raw/8/1e6; S["genome_constrained_MB_hi"]=C["constrained_hi"]*g_raw/8/1e6
S["genome_personal_diff_bits"]=C["referential_MB"]*8e6
S["bits_per_target"]=math.log2(C["neurons"])
S["brain_wiring_bits"]=C["synapses_neocortex"]*S["bits_per_target"]
S["brain_strength_bits"]=C["synapses_neocortex"]*C["bits_per_synapse"]
S["brain_total_bits"]=S["brain_wiring_bits"]+S["brain_strength_bits"]
S["brain_total_TB"]=S["brain_total_bits"]/8/1e12
S["brain_strength_TB"]=S["brain_strength_bits"]/8/1e12
S["ratio_brain_to_genome_raw"]=S["brain_total_bits"]/g_raw
S["ratio_brain_to_genome_constrained"]=S["brain_total_bits"]/S["genome_constrained_bits"]
S["log10_ratio_raw"]=math.log10(S["ratio_brain_to_genome_raw"]); S["log10_ratio_constrained"]=math.log10(S["ratio_brain_to_genome_constrained"])
S["ratio_brain_to_genome_brainshare"]=S["brain_total_bits"]/(g_raw*C["brain_expressed_frac"])
S["worm_surplus"]=C["worm_genome_bits"]/C["worm_matrix_bits"]
S["genome_equiv_bf16_params"]=g_raw/16; S["genome_equiv_int4_params"]=g_raw/4
S["constrained_equiv_bf16_params"]=S["genome_constrained_bits"]/16
rows=[]
for name,p,bib in MODELS:
    bits16=p*16
    rows.append(dict(model=name,params=p,bib=bib,bf16_GB=bits16/8/1e9,bits_bf16=bits16,
        x_genome_raw=bits16/g_raw, x_genome_constrained=bits16/S["genome_constrained_bits"],
        knowledge_bits=p*C["bits_per_param_knowledge"], knowledge_x_genome=p*C["bits_per_param_knowledge"]/g_raw,
        capacity_x_genome=p*C["bits_per_param_capacity"]/g_raw, brain_over_model=S["brain_total_bits"]/bits16))
S["models"]=rows
# energy
yr=365.25*24
S["brain_20y_MWh"]=C["brain_W"]*20*yr/1e6
S["brain_lifetime80_MWh"]=C["brain_W"]*80*yr/1e6
S["llama405_train_GWh"]=C["llama31_405b_gpu_h"]*C["h100_W"]/1e9
S["llama_total_train_GWh"]=C["llama31_total_gpu_h"]*C["h100_W"]/1e9
S["ratio_llama405_to_brain20y"]=S["llama405_train_GWh"]*1e3/S["brain_20y_MWh"]
S["ratio_h100_to_brain"]=C["h100_W"]/C["brain_W"]
S["brain_years_equiv_llama405"]=S["llama405_train_GWh"]*1e9/(C["brain_W"]*yr)
S["exp1"]=E1; S["exp2"]=E2; S["inputs"]=C
json.dump(S,open(f"{ROOT}/results/summary.json","w"),indent=1)

def sci(x,d=1):
    if x==0: return "0"
    e=int(math.floor(math.log10(abs(x)))); m=x/10**e
    return f"{m:.{d}f}e{e}" if abs(e)>=4 else (f"{x:,.0f}" if abs(x)>=100 else f"{x:.{d+1}g}")
def fmt(v):
    return f"{v:,.0f}" if v>=100 else (f"{v:.1f}" if v>=1 else f"{v:.3f}")
# ---- CSV tables for cgh table ---------------------------------------------
os.makedirs(f"{ROOT}/results/tables",exist_ok=True)
with open(f"{ROOT}/results/tables/t1_budget.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["Quantity","Bits","Bytes","Source"])
    for q,b,src in [
      ("Haploid genome, 2 bits per base",g_raw,"[nurk2022]"),
      ("Genome, xz on chr21 rate (measured)",S["genome_xz_bits"],"this work"),
      ("Genome, reference-free compressor",S["genome_refree_bits"],"[silva2020]"),
      ("Genome under selection (8.2%)",S["genome_constrained_bits"],"[rands2014]"),
      ("One person vs reference genome",S["genome_personal_diff_bits"],"[christley2009]"),
      ("Neocortex wiring list (36.3 bits per synapse)",S["brain_wiring_bits"],"[azevedo2009,pakkenberg2003]"),
      ("Neocortex synaptic strengths (4.7 bits each)",S["brain_strength_bits"],"[bartol2015]"),
      ("Llama 3.1 405B checkpoint, 16-bit",405e9*16,"[dubey2024]"),
      ("Llama 3.1 405B knowledge at 2 bits/param",405e9*2,"[allenzhu2024]")]:
        by=b/8
        w.writerow([q,sci(b,2),(f"{by/1e12:.1f} TB" if by>=1e12 else (f"{by/1e9:.1f} GB" if by>=1e9 else f"{by/1e6:.0f} MB")),src])
with open(f"{ROOT}/results/tables/t2_models.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["Model","Parameters","16-bit size","Raw genomes","Constrained genomes","Knowledge in raw genomes"])
    for r in rows:
        w.writerow([r["model"],sci(r["params"],2),(f'{r["bf16_GB"]:.2f} GB' if r["bf16_GB"]<10 else f'{r["bf16_GB"]:.0f} GB'),fmt(r["x_genome_raw"]),fmt(r["x_genome_constrained"]),fmt(r["knowledge_x_genome"])])
with open(f"{ROOT}/results/tables/t3_energy.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["Quantity","Value","Source"])
    for q,v,src in [("Whole brain power","20 W","[balasubramanian2021]"),("Grey-matter computation","3 W","[balasubramanian2021]"),
        ("One H100 GPU (TDP)","700 W","[llama31card]"),("GPU / brain power",f'{S["ratio_h100_to_brain"]:.0f}x',"this work"),
        ("Brain energy over 20 years",f'{S["brain_20y_MWh"]:.2f} MWh',"this work"),
        ("Llama 3.1 405B training (30.84M GPU-h x 700 W)",f'{S["llama405_train_GWh"]:.1f} GWh',"[llama31card]"),
        ("Training energy / 20 brain-years",f'{S["ratio_llama405_to_brain20y"]:,.0f}x',"this work"),
        ("Brain-years at 20 W for that energy",f'{S["brain_years_equiv_llama405"]:,.0f}',"this work")]:
        w.writerow([q,v,src])
with open(f"{ROOT}/results/tables/t4_measured.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["Object","Method","Bits per symbol","Size vs raw"])
    n=E1["acgt_len"]
    for meth,k in [("gzip -9 (ASCII)","gzip9_bpb"),("bzip2 -9 (ASCII)","bzip2_9_bpb"),("xz -9e (ASCII)","xz9e_bpb")]:
        w.writerow(["hg38 chr21, 40.1M bases",meth,f'{E1[k]:.3f}',f'{E1[k]/2*100:.1f}% of 2-bit'])
    bk=str(E1["best_markov_k"]); w.writerow(["hg38 chr21, 40.1M bases",f"order-{bk} Markov, held-out half",f'{E1["markov_crossentropy_bpb_test_half"][bk]:.3f}',f'{E1["markov_crossentropy_bpb_test_half"][bk]/2*100:.1f}% of 2-bit'])
    w.writerow(["Pythia-70M weights, native fp16 (4.2M-param sample)","xz -6",f'{E2["trained_fp16"]["xz6"]*16:.2f}',f'{E2["trained_fp16"]["xz6"]*100:.1f}%'])
    w.writerow(["Gaussian noise, matched std, fp16","xz -6",f'{E2["random_fp16"]["xz6"]*16:.2f}',f'{E2["random_fp16"]["xz6"]*100:.1f}%'])
    w.writerow(["Pythia-70M, 4-bit absmax codes","Shannon entropy",f'{E2["int4_code_entropy_bits_per_param"]:.2f}',f'{E2["int4_code_entropy_bits_per_param"]/16*100:.1f}% of 16-bit'])

# ---- Figures -------------------------------------------------------------
use()
fig,ax=plt.subplots(figsize=(COL_W,2.9))
items=[("C. elegans wiring matrix",C["worm_matrix_bits"],PALETTE[2]),
 ("C. elegans genome",C["worm_genome_bits"],PALETTE[2]),
 ("One person vs reference",S["genome_personal_diff_bits"],PALETTE[0]),
 ("Human genome under selection",S["genome_constrained_bits"],PALETTE[0]),
 ("Human genome, reference-free",S["genome_refree_bits"],PALETTE[0]),
 ("Human haploid genome, raw",g_raw,PALETTE[0]),
 ("Pythia-70M, 16-bit",E2["n_params"]*16,PALETTE[1]),
 ("Llama 2 7B, 16-bit",7e9*16,PALETTE[1]),
 ("Llama 3.1 405B, knowledge",405e9*2,PALETTE[1]),
 ("Llama 3.1 405B, 16-bit",405e9*16,PALETTE[1]),
 ("Neocortex synaptic strengths",S["brain_strength_bits"],PALETTE[3]),
 ("Neocortex explicit wiring + strengths",S["brain_total_bits"],PALETTE[3])]
y=range(len(items))
ax.barh(list(y),[math.log10(v) for _,v,_ in items],color=[c for *_,c in items],height=0.65)
ax.set_yticks(list(y)); ax.set_yticklabels([n for n,_,_ in items])
for i,(_,v,_) in enumerate(items): ax.text(math.log10(v)+0.1,i,f"{v:.1e}".replace("e+","e"),va="center",fontsize=6)
ax.set_xlabel(r"information (log$_{10}$ bits)"); ax.set_xlim(4,17.5)
ax.axvline(math.log10(g_raw),color=GREY,lw=0.6,ls="--")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=PALETTE[2],label="worm"),Patch(color=PALETTE[0],label="human genome"),Patch(color=PALETTE[1],label="neural network"),Patch(color=PALETTE[3],label="human brain")],loc="lower right",ncol=1)
savefig(fig,f"{ROOT}/figures/fig2_bits_ladder")

fig,axs=plt.subplots(1,2,figsize=(COL_W,2.2))
ax=axs[0]; ks=sorted(int(k) for k in E1["markov_crossentropy_bpb_test_half"])
ax.plot(ks,[E1["markov_crossentropy_bpb_test_half"][str(k)] for k in ks],marker="o",ms=3,color=PALETTE[0],label="order-k Markov (held out)")
ax.axhline(2,color=GREY,ls=":",lw=0.8,label="2-bit baseline")
ax.axhline(E1["xz9e_bpb"],color=PALETTE[3],ls="--",lw=0.8,label="xz -9e")
ax.set_xlabel("context length k (bases)"); ax.set_ylabel("bits per base"); ax.set_ylim(1.6,2.1); ax.legend(loc="lower left",fontsize=6)
panel_label(ax,"a")
ax=axs[1]
labs=["human DNA\n(chr21, xz)","Pythia-70M\n(fp16, xz)","Gaussian noise\n(fp16, xz)","Pythia-70M\n4-bit entropy"]
vals=[E1["xz9e_bpb"]/2,E2["trained_fp16"]["xz6"],E2["random_fp16"]["xz6"],E2["int4_code_entropy_bits_per_param"]/16]
ax.bar(labs,[v*100 for v in vals],color=[PALETTE[0],PALETTE[1],GREY,PALETTE[4]])
ax.tick_params(axis="x",labelsize=5.5)
for i,v in enumerate(vals): ax.text(i,v*100+1.5,f"{v*100:.0f}%",ha="center",fontsize=6.5)
ax.set_ylabel("xz size, % of dense code"); ax.set_ylim(0,110); panel_label(ax,"b")
savefig(fig,f"{ROOT}/figures/fig3_measured")
print(json.dumps({k:v for k,v in S.items() if k not in ("models","exp1","exp2","inputs")},indent=1))
for r in rows: print(r["model"],round(r["bf16_GB"],2),"GB",round(r["x_genome_raw"],3),round(r["knowledge_x_genome"],3))
