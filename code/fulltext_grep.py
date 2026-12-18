
import json,urllib.request,re,sys,time
m=json.load(open("data/doi_meta.json"))
pats={
"nurk2022":r"[^.]*(billion|Gbp|protein-coding)[^.]*\.",
"balasubramanian2021":r"[^.]*(\bW\b|watts?|20 W)[^.]*\.",
"zador2019":r"[^.]*(10\^?1[0-5]|bits|megabyte|MB|nucleotide|1 GB|GB)[^.]*\.",
"hawrylycz2012":r"[^.]*(\d+%|percent)[^.]*\.",
"sjostedt2020":r"[^.]*(\d+%|percent|brain-elevated|brain enriched)[^.]*\.",
"raichle2002":r"[^.]*(20%|2%|percent|watt|W\b)[^.]*\.",
"herculano2012":r"[^.]*(kcal|W\b|watt|20%|25%)[^.]*\.",
"fonseca2012":r"[^.]*(hours|kcal|h/d)[^.]*\.",
"shuvaev2024":r"[^.]*(compression|orders of magnitude|fold|\d+x|×)[^.]*\.",
"silva2020":r"[^.]*(bpb|bits per (base|symbol)|HoSa|human)[^.]*\.",
"koulakov2021":r"x",
}
out={}
for k,pat in pats.items():
    d=m[k]["doi"]
    try:
        j=json.loads(urllib.request.urlopen("https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/?format=json&email=oojianhongg@gmail.com&ids="+d,timeout=40).read())
        pmcid=(j.get("records") or [{}])[0].get("pmcid")
        if not pmcid: print(k,"no pmcid",j.get("records")); continue
        x=urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&retmode=xml&id="+pmcid.replace("PMC",""),timeout=60).read().decode()
        t=re.sub(r"<[^>]+>"," ",x); t=re.sub(r"\s+"," ",t)
        open(f"/tmp/ft_{k}.txt","w").write(t)
        hits=[h.group(0).strip() for h in re.finditer(pat,t)]
        out[k]=dict(pmcid=pmcid,n=len(t))
        print("==",k,pmcid,len(t))
        for h in hits[:8]: print("  -",h[:260])
    except Exception as e: print(k,"ERR",e)
    time.sleep(0.3)
