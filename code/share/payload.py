"""python3 payload.py <day> -> prints update/create payloads (new share style) for that day."""
import json,sys
D=sys.argv[1]; RAW="https://raw.githubusercontent.com/angacebiz-dev/gnf-media/main/"
S=json.load(open("share/sched_before.json")); S=S if isinstance(S,list) else list(S.values())[0]
specs={s["slot"][:16]:s for s in json.load(open("share_specs.json")) if "slot" in s}
cards={c["when"][:16]:c for c in json.load(open("cards4.json"))}
TAGS="#bibleverse #verseoftheday #christiantiktok #jesus #faith"
def cap(s): return f'{s["open"].rstrip(".")} 🙏 {s["ref"]} (BSB). {s["send"]} {s["close"]} Narration voice made with AI tools. {TAGS}'
def base(dt): return dict(autoPublish=True,draft=False,firstCommentText="",hasNotReadNotes=False,shortener=False,publicationDate=dict(dateTime=dt+":00",timezone="America/New_York"))
def combo(dt):
    s=specs[dt]
    return dict(base(dt),text=cap(s),media=[f"{RAW}sv/{s['id']}.mp4"],videoCoverMilliseconds=200,providers=[dict(network=n) for n in ("tiktok","facebook","instagram")],
      tiktokData=dict(title=f"God knew you needed this verse: {s['ref']}",privacyOption="PUBLIC_TO_EVERYONE",isAigc=True),facebookData=dict(type="REEL",title=f"God knew you needed this verse: {s['ref']}"),instagramData=dict(type="REEL",showReelOnFeed=True,isAiGenerated=True))
def photo(dt):
    c=cards[dt]; return dict(base(dt),text=c["caption"]+" #bibleverse #faith #jesus #hope",media=[f"{RAW}ig/{c['id']}_{dt[:10]}.jpg"],providers=[dict(network="facebook"),dict(network="instagram")],facebookData=dict(type="POST"),instagramData=dict(type="POST",isAiGenerated=False))
def ytonly(p):
    b=base(p["publicationDate"]["dateTime"][:16]); b.update(text=p["text"].replace("#christiantiktok","#shorts"),media=p["media"],videoCoverMilliseconds=200,providers=[dict(network="youtube")],youtubeData=p["youtubeData"]); return b
CONV={"2026-12-29T10:00":"2026-12-29T07:30","2026-12-29T20:30":"2026-12-29T12:30","2026-12-30T10:00":"2026-12-29T21:30","2026-12-30T20:30":"2026-12-30T07:30","2026-12-31T10:00":"2026-12-30T12:30","2026-12-31T20:30":"2026-12-30T21:30","2027-01-01T10:00":"2027-01-02T07:30","2027-01-01T20:30":"2027-01-02T12:30"}
NEWPHOTO=["2027-01-02T21:30","2027-01-03T07:30","2027-01-03T12:30","2027-01-03T21:30"]
def out(k,p,i): print(k, (p["id"],p["uuid"]) if p else "", "\n"+json.dumps(i,ensure_ascii=False)+"\n")
have=set()
for p in S:
    dt=p["publicationDate"]["dateTime"][:16]; n={x["network"] for x in p["providers"]}; 
    if dt=="2026-12-28T20:30": continue
    day=dt[:10]
    if n=={"tiktok"}:
        if day==D: out("COMBO "+dt,p,combo(dt))
    elif "youtube" in n:
        if day==D: out("YT "+dt,p,ytonly(p))
    elif (p.get("facebookData") or {}).get("type")=="REEL":
        if dt[11:] in("15:00","18:00"):
            have.add(dt)
            if day==D: out("COMBO "+dt,p,combo(dt))
        elif CONV[dt][:10]==D: out("PHOTO "+dt+" -> "+CONV[dt],p,photo(CONV[dt]))
for dt in sorted(specs):
    if dt[:10]==D and (dt[11:] in("15:00","18:00") or dt>="2027-01-04") and dt not in have: out("CREATE "+dt,None,combo(dt))
for dt in NEWPHOTO:
    if dt[:10]==D: out("CREATEPHOTO "+dt,None,photo(dt))
