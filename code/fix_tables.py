import re,glob,sys
for f in glob.glob(sys.argv[1]+"/paper/table_*.tex"):
    t=open(f).read()
    head,body=t.split("\\midrule",1)
    body,tail=body.split("\\bottomrule",1)
    def fix(s):
        s=re.sub(r"(?<!\\)%",r"\\%",s)
        s=re.sub(r"\[([a-z0-9_,]+)\]",lambda m:"\\citep{"+m.group(1)+"}",s)
        s=re.sub(r"(\d(?:\.\d+)?)e\+?(\d+)",lambda m:"$"+m.group(1)+"\\times10^{"+m.group(2)+"}$",s)
        s=re.sub(r"(\d)x\b",r"\1$\\times$",s)
        s=s.replace(" x 700 W"," $\\times$ 700 W").replace("log2 86.1","$\\log_2 86.1$")
        s=s.replace("$$\\log_2 86.1$\\times10^{9}$","$\\log_2(8.61\\times10^{10})$")
        return s
    body=fix(body)
    # caption % too
    head=re.sub(r"(?<![\\])(\d)%",r"\1\\%",head)
    t=head+"\\midrule"+body+"\\bottomrule"+tail
    t=t.replace("\\begin{tabular}","\\small\n\\begin{tabular}")
    open(f,"w").write(t)
    print(f); 
