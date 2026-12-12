# Created and owned by Shoukhin.
import json,re
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit:raise ValueError("invalid text")
    return x
import sqlite3
def run(d,db=":memory:"):
    pr=[ident(x) for x in rows(d["priority"],30)];threshold=num(d["threshold"],1,100)
    if not pr or len(set(pr))!=len(pr):raise ValueError("invalid roster")
    c=sqlite3.connect(db,timeout=5)
    try:
        c.execute("CREATE TABLE IF NOT EXISTS state(k INTEGER PRIMARY KEY CHECK(k=1),payload TEXT NOT NULL)");c.commit()
        with c:
            c.execute("BEGIN IMMEDIATE")
            r=c.execute("SELECT payload FROM state WHERE k=1").fetchone()
            s=json.loads(r[0]) if r else {"priority":pr,"threshold":threshold,"at":-1,"owner":None,"epoch":0,"streak":{k:0 for k in pr}}
            if s["priority"]!=pr or s["threshold"]!=threshold:raise ValueError("policy changed; new state required")
            out=[]
            for x in rows(d["snapshots"],1000):
                t=num(x["at"]);health=x["health"];fenced=set(ident(v) for v in rows(x["fenced"],30))
                if t<=s["at"] or set(health)!=set(pr) or any(type(v) is not bool for v in health.values()) or not fenced<=set(pr) or any(health[k] for k in fenced):raise ValueError("invalid snapshot")
                s["at"]=t
                for k in pr:s["streak"][k]=min(threshold,s["streak"][k]+1) if health[k] else 0
                owner=s["owner"];eligible=[k for k in pr if s["streak"][k]>=threshold]
                reason="unchanged"
                if owner is None:
                    if eligible:s["owner"]=eligible[0];s["epoch"]+=1;reason="initial_recommendation"
                    else:reason="no_qualified_candidate"
                elif not health[owner]:
                    if owner not in fenced:reason="blocked_missing_fencing_evidence"
                    elif eligible:s["owner"]=eligible[0];s["epoch"]+=1;reason="recommend_transition"
                    else:reason="no_qualified_candidate"
                out.append({"at":t,"owner":s["owner"],"epoch":s["epoch"],"reason":reason,"owner_healthy":health.get(s["owner"],False)})
            c.execute("INSERT INTO state VALUES(1,?) ON CONFLICT(k) DO UPDATE SET payload=excluded.payload",(json.dumps(s),))
        return {"events":out,"state":s}
    finally:c.close()
