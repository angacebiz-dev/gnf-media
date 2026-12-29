import json,os,bsb
R=["Read it with me. And when it's done, send it to someone you love.","Say it out loud with me. Then send it to someone you love.","Listen to it once. Then pass it on to somebody you love."]
C=["And if God's been good to you, type Amen.","If you believe it, type Amen.","Type Amen if you're trusting Him."]
M,D,N="God knew you needed this verse this morning.","God knew you needed this verse today.","God knew you needed this verse tonight."
T=[("01-04T10:00","Isaiah 40:31","...those who wait upon the LORD will renew their strength; they will mount up with wings like eagles; they will run and not grow weary, they will walk and not faint.",M,["Some days you'll soar.","Some days walking is enough."],"Send this to someone going back to work today.","15499824",0,0),
("01-04T12:00","Matthew 6:34","Therefore do not worry about tomorrow, for tomorrow will worry about itself. Today has enough trouble of its own.",D,["You only have to carry today."],"Send this to someone who's already worried about the whole year.","29160489",0,0),
("01-04T15:00","Galatians 6:9","Let us not grow weary in well-doing, for in due time we will reap a harvest if we do not give up.",D,["Nobody may have noticed what you did.","God did."],"Send this to someone who keeps showing up for everybody else.","10358039",0,0),
("01-04T18:00","Psalm 55:22","Cast your burden upon the LORD and He will sustain you...",D,["You don't have to put it down gently.","Just give it to Him."],"Send this to someone who's carrying too much.","5382494",0,0),
("01-04T20:30","Psalm 127:2","In vain you rise early and stay up late, toiling for bread to eat— for He gives sleep to His beloved.",N,["You did enough today.","You can rest now."],"Send this to someone who never stops working.","856148",0,0),
("01-05T10:00","Psalm 90:14","Satisfy us in the morning with Your loving devotion, that we may sing for joy and be glad all our days.",M,["Ask Him for a good day.","Before the phone gets you."],"Send this to someone who wakes up already tired.","18979877",6,1),
("01-05T12:00","Proverbs 3:5-6","Trust in the LORD with all your heart, and lean not on your own understanding; in all your ways acknowledge Him, and He will make your paths straight.",D,["It doesn't have to make sense to you yet."],"Send this to someone with a big decision to make.","31901298",44,1),
("01-05T15:00","James 1:5","Now if any of you lacks wisdom, he should ask God, who gives generously to all without finding fault, and it will be given to him.",D,["He won't make you feel dumb for asking."],"Send this to someone who doesn't know what to do next.","29160489",28,1),
("01-05T18:00","John 16:33","...In the world you will have tribulation. But take courage; I have overcome the world!",D,["He never said it would be easy.","He said He already won."],"Send this to someone who's having a rough start to the year.","12520339",50,0),
("01-05T20:30","Psalm 121:1-2","I lift up my eyes to the hills. From where does my help come? My help comes from the LORD, the Maker of heaven and earth.",N,["The One who made all of this is the One helping you."],"Send this to someone who needs help and won't ask for it.","3055764",26,0),
("01-06T10:00","Psalm 37:5","Commit your way to the LORD; trust in Him...",M,["Before you plan it, hand it over."],"Send this to someone starting something new.","13249112",12,1),
("01-06T12:00","Hebrews 4:16","Let us then approach the throne of grace with confidence, so that we may receive mercy and find grace to help us in our time of need.",D,["Not after you clean yourself up.","In your time of need."],"Send this to someone who thinks God is mad at them.","10358039",30,1),
("01-06T15:00","2 Corinthians 12:9","...My grace is sufficient for you, for My power is perfected in weakness...",D,["You don't have to be strong today.","He is."],"Send this to someone who's tired of being the strong one.","11005883",30,0),
("01-06T18:00","Isaiah 26:3","You will keep in perfect peace the steadfast of mind, because he trusts in You.",D,["Your mind keeps running.","Point it back at Him. As many times as it takes."],"Send this to someone who overthinks everything.","15341118",34,0),
("01-06T20:30","Psalm 63:6-7","When I remember You on my bed, I think of You through the watches of the night. For You are my help; I will sing for joy in the shadow of Your wings.",N,["Awake again? You've got company."],"Send this to someone who can't sleep.","35064512",26,1),
("01-07T10:00","Psalm 100:5","For the LORD is good, and His loving devotion endures forever; His faithfulness continues to all generations.",M,["He was good to the ones who came before you.","He'll be good to you."],"Send this to someone who prayed for you.","30720834",3,1),
("01-07T12:00","Micah 7:8","...Though I have fallen, I will arise; though I sit in darkness, the LORD will be my light.",D,["Falling isn't the end of the sentence."],"Send this to someone who messed up and feels stuck there.","5382494",1,1),
("01-07T15:00","John 14:27","Peace I leave with you; My peace I give to you. I do not give to you as the world gives. Do not let your hearts be troubled; do not be afraid.",D,["The world gives peace when everything's fine.","He gives it when it isn't."],"Send this to someone who's scared right now.","18089050",22,1),
("01-07T18:00","Psalm 27:14","Wait patiently for the LORD; be strong and courageous. Wait patiently for the LORD!",D,["He said it twice.","He knew waiting would be hard."],"Send this to someone who's still waiting.","4644481",3,1),
("01-07T20:30","Zephaniah 3:17","The LORD your God is among you; He is mighty to save. He will rejoice over you with gladness; He will quiet you with His love; He will rejoice over you with singing.",N,["He's not tired of you.","He's singing over you."],"Send this to someone who doesn't feel loved tonight.","856148",8,1)]
S=json.load(open("share_specs.json")); have={x["id"] for x in S}; ids=[]
for i,(w,ref,t,o,h,send,vid,ss,fl) in enumerate(T):
    ok,p,f=bsb.check(t,ref); assert ok,(ref,p,f)
    slot=f"2027-{w}:00"; ID=f"s_2027-{w[:5]}_{w[6:].replace(':','')}_"+"".join(c for c in ref.lower() if c.isalnum())
    x=dict(id=ID,vid=vid,ss=ss,flip=fl,ref=ref,text=t,open=o,read=R[i%3],hope=h,send=send,close=C[i%3],seed=80+i,slot=slot)
    if vid in("11005883",): x["br"]=-.12
    if ID not in have: S.append(x)
    ids.append(ID)
json.dump(S,open("ss.tmp","w"),ensure_ascii=False,indent=1); os.replace("ss.tmp","share_specs.json")
open("share/ids2.txt","w").write("\n".join(ids)+"\n"); print(len(S),len(ids))
