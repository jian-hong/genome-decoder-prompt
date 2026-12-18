
import json,urllib.request,urllib.parse,time,sys,re
dois=json.load(open(sys.argv[1]))
res={}
for k,d in dois.items():
    try:
        cr=json.loads(urllib.request.urlopen("https://api.crossref.org/works/"+urllib.parse.quote(d)+"?mailto=oojianhongg@gmail.com",timeout=40).read())["message"]
        ti=(cr.get("title") or [""])[0]; yr=((cr.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        au=[[x.get("given",""),x.get("family",x.get("name",""))] for x in (cr.get("author") or [])]
        jn=(cr.get("container-title") or [""])[0]
        res[k]=dict(doi=d,title=ti,year=yr,journal=jn,authors=au,volume=cr.get("volume"),issue=cr.get("issue"),page=cr.get("page") or cr.get("article-number"))
    except Exception as e:
        res[k]=dict(doi=d,error=str(e)); print(k,"CRERR",e); continue
    # pubmed abstract
    try:
        s=json.loads(urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term="+urllib.parse.quote(d+"[doi]"),timeout=40).read())
        ids=s["esearchresult"]["idlist"]
        if ids:
            ab=urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id="+ids[0],timeout=40).read().decode()
            res[k]["pmid"]=ids[0]; res[k]["abstract"]=ab
    except Exception as e: print(k,"PMERR",e)
    print(k,"|",res[k]["title"][:80],"|",res[k]["year"],res[k]["journal"][:30],"| pmid",res[k].get("pmid"))
    time.sleep(0.4)
json.dump(res,open(sys.argv[2],"w"),indent=1)
