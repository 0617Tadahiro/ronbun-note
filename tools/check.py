#!/usr/bin/env python3
"""公開前の点検。python3 tools/check.py で全記事を調べる。問題があれば PROB を出して終了コード1。"""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "tools"))
from en_check import check_en, HEADS
L = lambda p: json.load(open(os.path.join(R, p), encoding="utf-8"))
bad = []
ODD = ["くじで分け", "値打ち", "物差し", "片寄", "ならすと", "向きは同じ", "まん中の値", "効き目", "待たされた感じ"]
arts, books = L("articles.json")["articles"], L("books.json")["books"]
ids = [a["id"] for a in arts]
for k in ("id", "doi"):
    v = [a[k] for a in arts if a.get(k)]
    bad += ["%s が重なっている: %s" % (k, x) for x in set(v) if v.count(x) > 1]
files = {f[:-5] for f in os.listdir(os.path.join(R, "articles")) if f.endswith(".json")}
bad += ["一覧と本文ファイルが合わない: %s" % x for x in files ^ set(ids)]
for h in arts:
    if h["id"] not in files: continue
    a = L("articles/%s.json" % h["id"]); b = a["body"]
    bad += ["%s: %s" % (h["id"], x) for x in check_en(a)]
    bad += ["%s: 一覧と本文で %s が違う" % (h["id"], k) for k in h if h[k] != a.get(k)]
    # 読んだ人の指摘のくり返しを防ぐ（final_check.md）
    for j in re.findall(r"\{\{(.+?)\}\}", a["en"]["body"], re.S):
        if len(re.findall(r"。(?=.)", re.sub(r"「[^「」]*」|『[^』]*』|（[^）]*）", "", re.sub(r"「[^「」]*」|（[^（）]*）", "", j)))) > 0: bad.append(h["id"] + ": 長押しで2文以上出る: " + j[:30])
    bad += ["%s: 型5で直した言い方「%s」" % (h["id"], w) for w in ODD if w in b or w in h["summary"]]
    if re.findall(r"^## (.+)$", b, re.M) != list(HEADS): bad.append(h["id"] + ": 見出しの並びが決まりと違う")
    n = len(re.sub(r"\s|\*\*", "", re.sub(r"^##+ .*$", "", b, flags=re.M)))
    print(h["id"], "本文%d字" % n)
    if not 2400 <= n <= 12000: bad.append("%s: 本文 %d字（詳しい版は4,000字から。上限は12,000字）" % (h["id"], n))
    for c in a.get("charts", []):
        if not any(l.startswith(c["after"]["ja"]) for l in b.split("\n")): bad.append(h["id"] + ": グラフの位置が見つからない")
        if not any(re.sub(r"\{\{[^}]*\}\}", "", l).startswith(c["after"]["en"]) for l in a["en"]["body"].split("\n")): bad.append(h["id"] + ": 英語版のグラフの位置が見つからない: " + c["after"]["en"])
    if bool(a.get("book")) != bool(a.get("recall")): bad.append(h["id"] + ": book と recall（この本で振り返る）は両方そろえる")
CATS = json.loads(re.search(r"const CATS=(\[.*?\])", open(os.path.join(R, "index.html"), encoding="utf-8").read()).group(1))
bad += ["%s: 分野 cat が決まりにない: %s" % (h["id"], h.get("cat")) for h in arts if h.get("cat") not in CATS]
t = [x["title"] for x in books]
bad += ["本が重なっている: " + x for x in set(t) if t.count(x) > 1]
bad += ["本『%s』のつながる論文が無い: %s" % (x["title"], l["id"]) for x in books for l in x["links"] if l["id"] not in ids]
for x in bad: print("PROB", x)
print("問題 %d件" % len(bad)); sys.exit(bool(bad))
