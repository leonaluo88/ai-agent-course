import json, re, subprocess, sys, os, datetime
sys.path.insert(0, os.path.dirname(__file__))
from points import COURSE, CATS, CLUSTERS, MODULES, P, STORYLINE
from refs import R
from glossary import G, EXCLUDE
from lessons_a import L0, L1, L2
from lessons_b import L3, L4, L5
from lessons_c import L6, L7, L8

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT", os.path.join(HERE, "..", "web"))
LESSONS = [L0, L1, L2, L3, L4, L5, L6, L7, L8]
MOD = {m["id"]: m for m in MODULES}
CL = {c["id"]: c for c in CLUSTERS}

points = {}
for pid, mod, cl, st, title, pre, mastery in P:
    points[pid] = dict(id=pid, module=mod, cluster=cl, cat=CL[cl]["cat"], st=st, title=title,
                       pre=pre, mastery=mastery, status="active")
err = []
# 编号：按课堂中首次出现的顺序
order = []
where = {}
for L in LESSONS:
    for si, s in enumerate(L["steps"]):
        for pid in s.get("pts", []):
            if pid not in points: err.append(f"unknown point {pid}")
            if pid not in where:
                where[pid] = (L["id"], si); order.append(pid)
for pid in points:
    if pid not in where: err.append(f"point not taught: {pid}")
for i, pid in enumerate(order, 1): points[pid]["no"] = i
for pid, p in points.items():
    p["lesson"], p["step"] = where.get(pid, (None, None))
    for q in p["pre"]:
        if q not in points: err.append(f"{pid} pre missing {q}")
        elif points[q]["no"] > p["no"]: err.append(f"order: {pid}({p['no']}) before pre {q}({points[q]['no']})")
# 循环检测
seen, stack = set(), set()
def dfs(u):
    if u in stack: err.append("cycle at " + u); return
    if u in seen: return
    stack.add(u); [dfs(v) for v in points[u]["pre"]]; stack.discard(u); seen.add(u)
for u in points: dfs(u)

# 题目
questions = []
qids = set()
for L in LESSONS:
    L["mins"] = 0
    for si, s in enumerate(L["steps"]):
        s.setdefault("qs", []); s.setdefault("refs", []); s.setdefault("pts", [])
        L["mins"] += s["m"] + 2 * len(s["qs"])
        for q in s["qs"]:
            if q["id"] in qids: err.append("dup q " + q["id"])
            qids.add(q["id"])
            q["lesson"], q["step"] = L["id"], si
            q["points"] = s["pts"] or []
            questions.append(q)
        for r in s["refs"]:
            if r not in R: err.append("ref missing " + r)
        for m in s.get("main", []):
            for x in m["steps"]:
                if x >= len(L["steps"]): err.append(f"{L['id']} main step {x} out of range")
for pid, p in points.items():
    if not any(pid in q["points"] for q in questions): err.append("point without question " + pid)
# 主线 & 链接检查
for L in LESSONS:
    for s in L["steps"]:
        for m in re.findall(r'#lesson/(L\d)/(\d+)', s.get("html", "")):
            lid, si = m
            LL = [x for x in LESSONS if x["id"] == lid]
            if not LL or int(si) >= len(LL[0]["steps"]): err.append(f"bad link {lid}/{si} in {L['id']}")

# 缩写扫描
gl = {g[0] for g in G}
def texts():
    for L in LESSONS:
        for s in L["steps"]:
            yield s.get("html", ""); yield s["t"]
            for m in s.get("main", []): yield m["text"]
            for q in s["qs"]:
                yield q["q"]; yield q.get("why", "")
                for o in q.get("opts", []) + q.get("items", []) + q.get("hints", []): yield o
                for v in q.get("traps", {}).values(): yield v
    for p in points.values(): yield p["title"]; yield p["mastery"]
miss = set()
for t in texts():
    t2 = re.sub(r'<[^>]+>', ' ', t)
    for a in re.findall(r'(?<![A-Za-z])[A-Z]{2,}(?![A-Za-z])', t2):
        if a not in gl and a not in EXCLUDE: miss.add(a)
if miss: err.append("abbr not in glossary: " + ",".join(sorted(miss)))

if err:
    print("\n".join(err)); sys.exit(1)

# 拓扑图布局（Graphviz dot）
dot = ["digraph G{rankdir=TB;nodesep=0.25;ranksep=0.55;node[shape=box,width=1.75,height=0.5,fixedsize=true];"]
for pid in order: dot.append(f'"{pid}";')
for pid in order:
    for q in points[pid]["pre"]: dot.append(f'"{q}"->"{pid}";')
dot.append("}")
lay = json.loads(subprocess.run(["dot", "-Tjson"], input="\n".join(dot), capture_output=True, text=True, check=True).stdout)
bb = [float(x) for x in lay["bb"].split(",")]
pos = {}
for o in lay["objects"]:
    x, y = [float(v) for v in o["pos"].split(",")]
    pos[o["name"]] = [round(x, 1), round(bb[3] - y, 1)]
edges = []
for e in lay.get("edges", []):
    t, h = lay["objects"][e["tail"]]["name"], lay["objects"][e["head"]]["name"]
    pts = []
    for d in e.get("_draw_", []):
        if d.get("op") == "b": pts = [[round(a, 1), round(bb[3] - b, 1)] for a, b in d["points"]]
    edges.append({"from": t, "to": h, "d": pts})

for pid in order: points[pid]["xy"] = pos[pid]
data = {
    "course": COURSE, "cats": CATS, "clusters": CLUSTERS, "modules": MODULES,
    "points": [points[p] for p in order], "storyline": STORYLINE,
    "lessons": LESSONS, "questions": questions, "refs": R,
    "glossary": [dict(k=g[0], zh=g[1], en=g[2], d=g[3], abbr=g[4]) for g in G],
    "map": {"w": round(bb[2], 1), "h": round(bb[3], 1), "edges": edges},
    "built": datetime.date.today().isoformat(),
}
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(tpl.replace("/*__DATA__*/null", js))
cj = {k: v for k, v in data.items() if k != "map"}
open(os.path.join(OUT, "data", "course.json"), "w", encoding="utf-8").write(json.dumps(cj, ensure_ascii=False, indent=1))
tot = sum(L["mins"] for L in LESSONS)
print(f"ok: {len(points)} points, {len(questions)} questions, {sum(len(L['steps']) for L in LESSONS)} steps, {tot} min (~{tot/60:.1f} h)")
