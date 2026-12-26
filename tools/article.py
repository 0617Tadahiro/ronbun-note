"""記事の原稿を日本語と英語の組で書き、articles/<id>.json にする。
S=[H(見出し), S3(小見出し,英語), P((日本語,英語),...), T(用語,英語名,(日,英)...), N(題,英題,(日,英)...)] を作り save() を呼ぶ。{{もとの日本語}} は自動で付く。
G={"語":("意味","発音記号")} は、最初に出てくる所に意味を付ける（その論文だけの特別な意味の語だけ。ふつうは空でよい）。一覧（articles.json）と books.json は別に足す。"""
import json,re,os
H=lambda j:("h",j,"",[]); S3=lambda j,e:("s",j,e,[]); P=lambda *s:("p","","",list(s))
T=lambda j,e,*s:("t",j,e,list(s)); N=lambda j,e,*s:("n",j,e,list(s))
HEADS={"結論":"Conclusion","論文の背景":"Background of the paper","問いとデータ":"Question and data","分析の方法":"Method","明らかになったこと":"Findings","結果の確かさ":"How sure are the results?","実務への示唆":"Lessons for work"}
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
def gloss(t,G):
    for w,(m,i) in G.items():
        parts=re.split(r"(\{\{[^}]*\}\}|\[\[[^\]]*\]\]|〈[^〉]*〉|^##+ .*$)",t,flags=re.M)
        for n,x in enumerate(parts):
            if n%2: continue
            k=re.search(r"(?<![A-Za-z-])"+re.escape(w)+r"(?![A-Za-z-])",x)
            if k: parts[n]=x[:k.start()]+f"[[{w}|{m}|{i}]]"+x[k.end():]; break
        else: print("見つからない語",w)
        t="".join(parts)
    return t
def save(S,head,en_headline,paper,charts=None,G={},recall=None,reread=None):   # 読書カードの本の論文は head に book={"id","title","author"}、recall=[{"section","text"}]、reread=[章]
    ja,en=[],[]
    for k,tj,te,ss in S:
        J="".join(a for a,_ in ss); E=" ".join(b+"{{"+a+"}}" for a,b in ss)
        if k=="h": ja.append("## "+tj); en.append("## "+HEADS[tj])
        elif k=="s": ja.append("### "+tj); en.append("### "+te)
        elif k=="p": ja.append(J); en.append(E)
        elif k=="t": ja.append(f"**用語**：〈{tj}〉{J}"); en.append(f"**Term**: 〈{te}〉{E}")
        else: ja.append(f"**補足**：〈{tj}〉{J}"); en.append(f"**Note**: 〈{te}〉{E}")
    a=dict(head); a["body"]="\n\n".join(ja); a["en"]={"level":1,"headline":en_headline,"body":gloss("\n\n".join(en),G)}
    if charts: a["charts"]=charts
    if recall: a["recall"]=recall; a["reread"]=reread or []
    a["paper"]=paper
    json.dump(a,open(R+"articles/"+head["id"]+".json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    n=len(re.sub(r"\s|\*\*","",re.sub(r"^##+ .*$","",a["body"],flags=re.M))); print(head["id"],n,"字")
