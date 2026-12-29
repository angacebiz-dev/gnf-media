import sys,os,json,urllib.request
from concurrent.futures import ThreadPoolExecutor
import rijks
UA={"User-Agent":"Mozilla/5.0","AIC-User-Agent":"GNF"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
def one(a):
    n,src,i=a.split(":"); p=f"im/{n}.jpg"
    try:
        if src=="a":
            d=json.loads(get(f"https://api.artic.edu/api/v1/artworks/{i}?fields=title,artist_display,date_display,image_id,is_public_domain"))["data"]; assert d["is_public_domain"]
            for w in ("1686","843"):
                try: b=get(f"https://www.artic.edu/iiif/2/{d['image_id']}/full/{w},/0/default.jpg"); break
                except Exception as e: err=e
            m=f"{d['title']} | {d['artist_display']} | {d['date_display']}"
        elif src=="c":
            d=json.loads(get(f"https://openaccess-api.clevelandart.org/api/artworks/{i}"))["data"]; assert d["share_license_status"]=="CC0"
            b=get(d["images"]["print"]["url"]); m=f"{d['title']} | {(d.get('creators') or [{}])[0].get('description')} | {d['creation_date']}"
        else:
            d=rijks.info(i); u=d["img"].replace("/full/max/","/full/2400,/"); b=get(u); m=f"{d['title']} | {d['artist']} | {d['date']}"
        open(p,"wb").write(b)
        from PIL import Image; im=Image.open(p).convert("RGB"); im.save(p,quality=93); return f"{n} {im.size} {m}"
    except Exception as e: return f"FAIL {a} {e!r}"
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(one,sys.argv[1:]): print(r.replace("\n","; "))
