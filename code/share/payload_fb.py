"""Dec 31 2026: Facebook gets its own posts. python3 payload_fb.py <saved getScheduledPosts files...>"""
import json,sys
RAW="https://raw.githubusercontent.com/angacebiz-dev/gnf-media/main/"
P={}
for f in sys.argv[1:]:
    for p in json.load(open(f))["data"]: P[p["id"]]=p
now="2026-12-31T13:30"
sp=json.load(open("share_specs.json")); fb={s["fbslot"]:s for s in sp if "fbslot" in s}
def show(k,p,b): print("##",k,(p or {}).get("id",""),(p or {}).get("uuid","")); print(json.dumps(b,ensure_ascii=False)); print()
def base(dt): return dict(autoPublish=True,draft=False,firstCommentText="",hasNotReadNotes=False,shortener=False,publicationDate=dict(dateTime=dt+":00",timezone="America/New_York"))
for p in sorted(P.values(),key=lambda p:p["publicationDate"]["dateTime"]):
    dt=p["publicationDate"]["dateTime"][:16]; n={x["network"] for x in p["providers"]}
    if not(now<dt<"2027-01-05"): continue
    if n=={"tiktok","facebook","instagram"} and "God knew" in p["text"]:
        b=base(dt); b.update(text=p["text"],media=p["media"],videoCoverMilliseconds=200,providers=[{"network":"tiktok"},{"network":"instagram"}],tiktokData=dict(title=p["tiktokData"]["title"],privacyOption="PUBLIC_TO_EVERYONE",isAigc=True),instagramData=dict(type="REEL",showReelOnFeed=True,isAiGenerated=True))
        show("UPD-TI "+dt,p,b)
    if n=={"youtube"} and p["youtubeData"]["type"]=="short":
        t=p["text"].replace("#shorts","#faith"); t=t if "AI tools" in t else t.replace(" #"," Narration voice made with AI tools. #",1)
        b=base(dt); y=p["youtubeData"]; b.update(text=t,media=p["media"],videoCoverMilliseconds=p.get("videoCoverMilliseconds",200),providers=[{"network":"youtube"},{"network":"facebook"}],youtubeData=dict(title=y["title"],type="short",privacy="public",tags=y["tags"],category="EDUCATION",madeForKids=False,isAiGeneratedContent=True),facebookData=dict(type="REEL",title=y["title"],isAiGenerated=True))
        show("UPD-YF "+dt,p,b)
for dt,s in sorted(fb.items()):
    b=base(dt); b.update(text=f'{s["open"].rstrip(".")} 🙏 {s["ref"]} (BSB). {" ".join(s["hope"])} {s["send"]} Narration voice made with AI tools. #bibleverse #faith #jesus #hope',media=[f"{RAW}sv/{s['id']}.mp4"],videoCoverMilliseconds=200,providers=[{"network":"facebook"}],facebookData=dict(type="REEL",title=f'{s["open"].rstrip(".")}: {s["ref"]}',isAiGenerated=True))
    show("NEW-FB "+dt,None,b)
