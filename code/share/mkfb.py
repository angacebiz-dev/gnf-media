import json,copy
S=json.load(open("share_specs.json")); by={s["id"]:s for s in S}
Q={"s_2026-12-31_2030_psalm3115":"What are you leaving in His hands tonight?",
"s_2027-01-01_1000_genesi11":"What are you hoping God begins in you this year?",
"s_2027-01-01_1200_deuter318":"What are you walking into this year?",
"s_2027-01-01_2030_exodus3314":"Where do you need His rest tonight?",
"s_2027-01-02_1000_psalm119105":"What step is He showing you right now?",
"s_2027-01-02_1200_isaiah557":"What would coming back look like for you?",
"s_2027-01-02_2030_isaiah4422":"What do you need to stop holding against yourself?",
"s_2027-01-03_1000_psalm11918":"What are you reading in the Bible right now?",
"s_2027-01-03_1200_matthe1128":"What have you been carrying?",
"s_2027-01-03_2030_psalm621":"What helps you slow down on a Sunday night?",
"s_2027-01-04_1000_isaiah4031":"Which one is today? Soaring, running, or walking?",
"s_2027-01-04_1200_matthew634":"What's one thing you can leave for tomorrow?",
"s_2027-01-04_2030_psalm1272":"What can wait until morning?"}
R=["Read it with me, slowly.","Listen to it once, all the way through.","Say it out loud with me."]
ids=[]
for i,(k,q) in enumerate(Q.items()):
    s=copy.deepcopy(by[k]); s["id"]="f"+k[1:]; s["read"]=R[i%3]; s["send"]=q; s["close"]="Follow for more."; s.pop("slot",None); s["fbslot"]=k[2:12]+"T"+k[13:15]+":"+k[15:17]; s["seed"]=s.get("seed",1)+500; s["flip"]=0 if s.get("flip") else 1
    if s["id"] not in by: S.append(s)
    ids.append(s["id"])
json.dump(S,open("share_specs.json","w"),indent=1,ensure_ascii=False); open("share/idsf.txt","w").write("\n".join(ids)+"\n")
