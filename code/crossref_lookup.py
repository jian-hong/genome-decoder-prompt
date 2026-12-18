
import json,urllib.request,urllib.parse,traceback,difflib,sys,time
qs = json.load(open(sys.argv[1]))
out={}
for k,t in qs:
    u="https://api.crossref.org/works?"+urllib.parse.urlencode({"query.bibliographic":t,"rows":4,"mailto":"oojianhongg@gmail.com"})
    try:
        j=json.loads(urllib.request.urlopen(u,timeout=40).read())
        items=j["message"]["items"]
        best=max(items,key=lambda it: difflib.SequenceMatcher(None,((it.get("title") or [""])[0]).lower(),t.lower()).ratio())
        it=best
        ti=(it.get("title") or [""])[0]
        s=difflib.SequenceMatcher(None,ti.lower(),t.lower()).ratio()
        a=it.get("author") or []
        dp=(it.get("issued") or {}).get("date-parts") or [[None]]
        o=dict(score=round(s,2),title=ti,doi=it.get("DOI"),year=dp[0][0],journal=((it.get("container-title") or [""])[0]),authors=[[x.get("given",""),x.get("family",x.get("name",""))] for x in a],volume=it.get("volume"),issue=it.get("issue"),page=it.get("page"),article=it.get("article-number"),type=it.get("type"))
        out[k]=o
        print(k,o["score"],"|",ti[:75],"|",o["doi"],o["year"],o["journal"][:30],o["volume"],o["page"] or o["article"],"|",[x[1] for x in o["authors"]][:3])
    except Exception as e:
        print(k,"ERR"); traceback.print_exc()
    time.sleep(0.3)
json.dump(out,open(sys.argv[2],"w"),indent=1)
