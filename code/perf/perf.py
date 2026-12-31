"""python3 perf.py <since YYYY-MM-DD ET> <files saved by getAnalyticsDataByMetrics ...>  -> medians + every post, per platform. Only posts 24+ h old count."""
import json,sys,statistics as st
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
ET=ZoneInfo("America/New_York"); now=datetime.now(ET); since=datetime.fromisoformat(sys.argv[1]).replace(tzinfo=ET)
COL=dict(TK=("TKPO02","TKPO05","TKPO07","TKPO08","TKPO10"),FB=("FBRE02","FBRE05","FBRE10","FBRE08","FBRE07"),IG=("IGRE02","IGRE03","IGRE23","IGRE10","IGRE21"),YT=("YTVP02","YTVP17","YTVP06","YTVP09","YTVP12"))
def num(v):
    try: return float(v)
    except: return 0.0
def kind(t):
    if "God knew you needed" in t: return "share-ask" if ("Send " in t or "Share it" in t) else "verse-no-ask"
    if "excuses" in t: return "cartoon"
    if "woke up next to" in t.lower(): return "cartoon"
    return "other"
for f in sys.argv[2:]:
    d=json.load(open(f)); h=d["headers"][0]["columns"]; p=h[0][:2]; c=[h.index(x) for x in COL[p]]; R=[]
    for r in d["rows"]:
        t=datetime.strptime(r[c[0]][:14],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc).astimezone(ET)
        if t>=since: R.append((t,r[c[1]].replace("\n"," "),num(r[c[2]]),num(r[c[3]]),num(r[c[4]])))
    old=[x for x in R if now-x[0]>=timedelta(hours=24)]
    print(f"\n== {p}: {len(R)} posts, {len(old)} are 24+ h old (last number = shares; on FB it is all actions)")
    for k in ("share-ask","verse-no-ask","cartoon","other"):
        g=[x for x in old if kind(x[1])==k]
        if g: print(f"  {k}: n={len(g)} median views {st.median(x[2] for x in g):.0f}, best {max(x[2] for x in g):.0f}, under 30 views: {sum(x[2]<30 for x in g)}, likes {sum(x[3] for x in g):.0f}, shares/actions {sum(x[4] for x in g):.0f}")
    for x in sorted(R,key=lambda x:x[0]): print("   ",x[0].strftime("%a %b %d %H:%M"),"" if now-x[0]>=timedelta(hours=24) else "(new)",int(x[2]),"v",int(x[3]),"l",int(x[4]),"s",x[1][:70])
