import json,re
m=json.load(open("data/doi_meta.json"))
use=["zador2019","shuvaev2024","nurk2022","rands2014","azevedo2009","pakkenberg2003","bartol2015","balasubramanian2021","fonseca2012","herculano2012","boyd2011","anderson1981","braude1988","tadros2009","huttenlocher1979","petanjek2011","plomin2015","christley2009","stanley2009","hawrylycz2012","sperry1963","attwell2001","laughlin1998","isler2009","silva2020","shannon1948","herculano2009","aiello1995","rissanen1978"]
def esc(s): return s.replace("&","\\&").replace("%","\\%")
out=[]
for k in use:
    d=m[k]; au=d["authors"]
    names=[(f"{fam}, {giv}" if giv else fam) for giv,fam in au] or ["International Human Genome Sequencing Consortium"]
    if len(names)>10: names=names[:10]+["others"]
    title=d["title"]
    if title.isupper(): title=title.title()
    title=re.sub(r"<[^>]+>","",title)
    out.append("@article{%s,\n  title = {{%s}},\n  author = {%s},\n  journal = {%s},\n  year = {%s},\n  volume = {%s},\n  pages = {%s},\n  doi = {%s}\n}\n"%(k,esc(title)," and ".join(names),esc(d["journal"]),d["year"],d.get("volume") or "",(d.get("page") or "").replace("-","--"),d["doi"]))
web="""@misc{llama31card,
  title = {{Llama 3.1 Model Card}},
  author = {{Meta}},
  year = {2024},
  howpublished = {\\url{https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md}},
  note = {Accessed 17 December 2026}
}
@misc{ucschg38,
  title = {{UCSC Genome Browser hg38 chromosome 21 FASTA (chr21.fa.gz)}},
  author = {{UCSC Genome Browser}},
  howpublished = {\\url{https://hgdownload.soe.ucsc.edu/goldenPath/hg38/chromosomes/}},
  year = {2026},
  note = {Accessed 17 December 2026}
}
@misc{pythia70m,
  title = {{EleutherAI/pythia-70m model weights (model.safetensors)}},
  author = {{EleutherAI}},
  howpublished = {\\url{https://huggingface.co/EleutherAI/pythia-70m}},
  year = {2023},
  note = {Accessed 17 December 2026}
}
"""
open("paper/refs.bib","w").write(open("paper/refs_arxiv.bib").read()+"\n"+"\n".join(out)+"\n"+web)
print("ok",len(use))
