import json, os, re, shutil, bsb
bsb.BOOKS.setdefault("Nehemiah","nehemiah")
S = {}
S["stones"] = dict(hook=["60 SECONDS FROM THE BIBLE","WHY DID GOD WANT","12 ROCKS FROM A RIVER?"], gold=["stones","twelve","remember","river","across"],
src={"cl":"stcl","st":"st1791","raph":"straph"}, crop={"cl":".02,.02,.97,.95","st":".18,.135,.785,.425","raph":".01,.01,.99,.9"},
labels={"cl":["THE JORDAN","Caspar Luyken, Crossing the Jordan, 1712 · Rijksmuseum"],
"st":["TWELVE STONES","Taking Twelve Stones from the Jordan, print, 1791 · Rijksmuseum"],
"raph":["THE ARK","After Raphael, Crossing the Jordan, 16th century · AIC"]}, script='''## Opening
@cl 0.5,0.5
Israel had finally crossed the river. Then God sent twelve men back into the middle of it, to get rocks. Why?
## The river
@raph 0.5,0.5
"The priests carrying the ark of the covenant of the LORD stood firm on dry ground in the middle of the Jordan..." — Joshua 3:17
After forty years in the wilderness, they were across. You'd think the next order would be, keep moving.
@st 0.5,0.5
"...Take up for yourselves twelve stones from the middle of the Jordan..." — Joshua 4:3
One stone for each tribe, carried out on their shoulders.
## The question
@cl 0.45,0.4
And God told them what the rocks were for.
"...In the future, when your children ask, 'What do these stones mean to you?'" — Joshua 4:6
@st 0.6,0.45
"you are to tell them, 'Israel crossed the Jordan on dry ground.'" — Joshua 4:22
It was a memorial. Something you could point at years later and say, God got us through that.
## Before what's next
@raph 0.45,0.4
There was a lot still ahead of them. But first they stopped, and marked what God had already done.
## Close
@cl 0.5,0.5
Before this year ends, what's one stone you'd pick up from it? Tell me below, and follow for a Bible story every day.
''')
S["vision"] = dict(hook=["WHAT THE BIBLE SAYS","WITHOUT A VISION","THE PEOPLE PERISH?"], gold=["vision","visions","listening","half","word"],
src={"bru":"vibru","sam":"visam","sol":"visol"}, crop={"bru":".11,.085,.9,.9","sam":".04,.03,.96,.91","sol":".04,.04,.97,.83"},
labels={"bru":["THE PROVERB","Abraham de Bruyn, Solomon Writes Proverbs, 1583 · Rijksmuseum"],
"sam":["SAMUEL AND ELI","Valentine Green after John Singleton Copley, 1780 · Rijksmuseum"],
"sol":["SOLOMON PRAYS","After Hans Holbein, Solomon Prays for Wisdom, 1538 · Rijksmuseum"]}, script='''## Opening
@bru 0.5,0.4
Without a vision, the people perish. You'll see that one on a lot of New Year's goals. But here's the whole verse.
## The proverb
@bru 0.6,0.35
"Where there is no vision, the people cast off restraint; but blessed is he who keeps the Law." — Proverbs 29:18
Some older translations say perish. And the second half usually gets left off.
## The word
@sam 0.5,0.35
The Hebrew word for vision there isn't really our word for goals. It's a word for what God showed His prophets.
You can see it when Samuel was a boy.
"...the word of the LORD was rare, and visions were scarce." — 1 Samuel 3:1
@sam 0.6,0.45
So the proverb is closer to this. When people stop hearing from God, they come loose.
## Your plans
@sol 0.6,0.5
That doesn't make your goals wrong. Proverbs talks about plans too.
"A man's heart plans his course, but the LORD determines his steps." — Proverbs 16:9
@sam 0.65,0.4
So make the list. Just start where Samuel started.
"...\"Speak, for Your servant is listening.\"" — 1 Samuel 3:10
## Close
@bru 0.5,0.45
Had you ever heard the second half of that verse? Type Amen, and follow for a Bible story every day.
''')
S["noah"] = dict(hook=["60 SECONDS FROM THE BIBLE","WHAT DID NOAH SEE","ON NEW YEAR'S DAY?"], gold=["dry","first","remembered","altar","waiting"],
src={"bon":"nobon","ark":"no1626","wier":"nowier"}, crop={"bon":".01,.01,.99,.99","ark":".05,.065,.955,.86","wier":".03,.03,.97,.96"},
labels={"bon":["OUT OF THE ARK","After Raphael, Descent from the Ark, 1544 · AIC"],
"ark":["THE ARK","Noah Leaves the Ark, engraving, 1626 · Rijksmuseum"],
"wier":["THE ALTAR","Jan Wierix, Noah's Sacrifice, drawing, 1606 · AIC"]}, script='''## Opening
@bon 0.5,0.5
The Bible puts a date on the end of the flood. The first day of the first month. So what did Noah see on New Year's Day?
## Shut in
@ark 0.5,0.4
By then he'd been in the ark for more than ten months. The rain had stopped a long time ago. And they were still inside, waiting.
"But God remembered Noah..." — Genesis 8:1
## Day one
@bon 0.4,0.3
"...on the first day of the first month, the waters had dried up from the earth..." — Genesis 8:13
@ark 0.7,0.4
"...So Noah removed the covering from the ark and saw that the surface of the ground was dry." — Genesis 8:13
Dry ground. His calendar wasn't ours, so it wasn't January first. But it was day one of a new year.
## Still waiting
@bon 0.6,0.5
And here's the part that's easy to miss. He didn't walk out that day. It was almost two more months before God said this.
"\"Come out of the ark...\"" — Genesis 8:16
@wier 0.5,0.55
And the first thing we're told he built was an altar to the Lord.
So if it's a new year, and you're still waiting on a door to open, Noah knew that feeling. God hadn't forgotten him.
## Close
@bon 0.5,0.5
What are you still waiting on this year? Type Amen, and tell me which story we should do next. Follow for more.
''')
S["nehemiah"] = dict(hook=["60 SECONDS FROM THE BIBLE","WHAT DID NEHEMIAH DO","BEFORE HE ANSWERED?"], gold=["prayed","fear","rebuild","wall","afraid"],
src={"king":"nh1430","hol":"nhhol","wei":"nhwei","luy":"nhluy"}, crop={"king":".02,.02,.98,.97","hol":".13,.265,.85,.87","wei":".04,.05,.955,.92","luy":".02,.03,.97,.96"},
labels={"king":["THE KING OF PERSIA","Dutch Bible page, Nehemiah and the King, c. 1430 · AIC"],
"hol":["THE NEWS","Veit Rudolf Specklin after Hans Holbein, Nehemiah Hears About Jerusalem, 1538 · Rijksmuseum"],
"wei":["JERUSALEM","After Jan Luyken, Rebuilding the Walls, 1708 · Rijksmuseum"],
"luy":["THE WALLS","Jan Luyken, Rebuilding the Walls, 1712 · Rijksmuseum"]}, script='''## Opening
@king 0.45,0.5
The king of Persia asked Nehemiah what he wanted. And Nehemiah did one thing before he answered.
## The news
@hol 0.5,0.5
He'd heard that Jerusalem's wall was broken down, and he wept over it for days.
@king 0.3,0.5
Nehemiah was the king's cupbearer. He had never been sad in front of him. Until that day.
"...Why is your face sad, though you are not ill?..." — Nehemiah 2:2
"...I was overwhelmed with fear" — Nehemiah 2:2
## The question
@king 0.65,0.35
"\"What is your request?\" replied the king. So I prayed to the God of heaven" — Nehemiah 2:4
Right there, in the middle of the conversation. One quick prayer, between the question and the answer.
## The ask
@wei 0.5,0.35
Then he asked for something huge.
"...send me to Judah, to the city where my fathers are buried, so that I may rebuild it." — Nehemiah 2:5
@luy 0.65,0.35
The king said yes. And later, the Bible gives us the count.
"So the wall was completed in fifty-two days..." — Nehemiah 6:15
He was afraid. He prayed anyway. And then he asked.
## Close
@luy 0.4,0.5
What are you hoping to rebuild this year? Tell me below, and follow for a Bible story every day.
''')
if __name__ == "__main__":
    bad = 0
    for k, v in S.items():
        d = f"sh/{k}"; os.makedirs(d + "/p", exist_ok=True); os.makedirs(d + "/img", exist_ok=True); open(f"{d}/script.md", "w").write(v["script"])
        for a, b in v["src"].items(): shutil.copy(f"im/{b}.jpg", f"{d}/img/{a}.jpg")
        os.system(f"python3 doc_crop.py {d} " + " ".join(f"{a}={c}" for a, c in v["crop"].items()))
        json.dump(dict(hook=v["hook"], next="A BIBLE STORY EVERY DAY", labels=v["labels"], gold=v["gold"]), open(f"{d}/conf.json", "w"), indent=1, ensure_ascii=False)
        for l in v["script"].splitlines():
            m = re.match(r'^"(.*)" — (.+)$', l.strip())
            if m:
                ok, piece, full = bsb.check(m.group(1), m.group(2))
                if not ok: bad += 1; print("FAIL", k, m.group(2), "|", piece, "||", full)
            elif ' — ' in l: print("NOMATCH?", k, l[:80])
        print(k, "words", sum(len(re.sub(r' — .*','',l).split()) for l in v["script"].splitlines() if l.strip() and not l.startswith(("#", "@"))))
    print("BAD", bad)
