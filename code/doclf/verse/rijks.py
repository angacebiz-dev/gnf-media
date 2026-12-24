import json, sys, os, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
def g(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent":"Mozilla/5.0 GNF","Accept":"application/ld+json"}), timeout=60).read())
def ts_(p):
    ts=p.get("timespan")
    return "" if not ts else (" ".join(x.get("content","") for x in ts.get("identified_by",[]) if x.get("content")) or ts.get("begin_of_the_begin","")[:4])
def info(oid,img=True):
    d=g(f"https://id.rijksmuseum.nl/{oid}")
    names=[n["content"] for n in d.get("identified_by",[]) if n.get("type")=="Name"]; p=d.get("produced_by",{}); arts=[]; date=ts_(p)
    for part in p.get("part",[p]):
        for c in part.get("carried_out_by",[]):
            for nn in c.get("notation",[]):
                if nn.get("@language")=="en": arts.append(nn["@value"])
        date=date or ts_(part)
    im=None
    if img:
        for v in d.get("shows",[]):
            for do in g(v["id"]).get("digitally_shown_by",[]):
                for ap in g(do["id"]).get("access_point",[]): im=ap["id"]
    return dict(title=names[0] if names else "",artist=", ".join(dict.fromkeys(arts)),date=date,img=im)
def s1(o):
    try: i=info(o,False); return f"RIJ {o} | {i['title'][:90]} | {i['artist'][:50]} | {i['date']}"
    except Exception as e: return f"{o} ERR"
if __name__=="__main__":
    for q in sys.argv[1:]:
        print("##",q)
        try: d=g(f"https://data.rijksmuseum.nl/search/collection?title={urllib.parse.quote(q)}&imageAvailable=true")
        except Exception as e: print(e); continue
        ids=[x["id"].rsplit("/",1)[1] for x in d.get("orderedItems",[])][:14]
        with ThreadPoolExecutor(8) as ex: print("\n".join(ex.map(s1,ids)))
