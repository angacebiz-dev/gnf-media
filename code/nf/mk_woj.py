import json
P=lambda n: f"nf/woj/img/{n}.jpg"
B=[ # (img, kind, text, ref)
("children","title","JESUS ON FEAR AND WORRY","His own words, read slowly"),
("children","line","Jesus talked about fear and worry more than most of us remember. Here are His own words from the Gospels, read slowly. Between them, just one line on where He was and who He was talking to. If you're anxious today, put this on and let His words do the work.",None),
("sermon","head","On a hillside","Matthew 6"),
("sermon","line","On a hillside in Galilee, to a crowd of ordinary people worried about food and clothes, Jesus said:",None),
("sermon","verse","Therefore I tell you, do not worry about your life, what you will eat or drink; or about your body, what you will wear. Is not life more than food, and the body more than clothes?","Matthew 6:25"),
("pxh/16130589","verse","Look at the birds of the air: They do not sow or reap or gather into barns, and yet your heavenly Father feeds them. Are you not much more valuable than they?","Matthew 6:26"),
("pxh/1911869","verse","Who of you by worrying can add a single hour to his life?","Matthew 6:27"),
("preach","verse","Therefore do not worry, saying, ‘What shall we eat?’ or ‘What shall we drink?’ or ‘What shall we wear?’","Matthew 6:31"),
("preach","verse","For the Gentiles strive after all these things, and your heavenly Father knows that you need them.","Matthew 6:32"),
("pxh/14024555","verse","But seek first the kingdom of God and His righteousness, and all these things will be added unto you.","Matthew 6:33"),
("pxh/16672664","verse","Therefore do not worry about tomorrow, for tomorrow will worry about itself. Today has enough trouble of its own.","Matthew 6:34"),
("field","head","To His disciples","Luke 12"),
("field","line","In Luke's Gospel, Jesus says it to His disciples, and adds something:",None),
("field","verse","Therefore I tell you, do not worry about your life, what you will eat, or about your body, what you will wear.","Luke 12:22"),
("pxh/29286043","verse","Consider the ravens: They do not sow or reap, they have no storehouse or barn; yet God feeds them. How much more valuable you are than the birds!","Luke 12:24"),
("children","verse","Do not be afraid, little flock, for your Father is pleased to give you the kingdom.","Luke 12:32"),
("samaria","head","Sending out the twelve","Matthew 10"),
("samaria","line","Sending His twelve disciples out, knowing they would face opposition, Jesus told them:",None),
("samaria","verse","Are not two sparrows sold for a penny? Yet not one of them will fall to the ground apart from the will of your Father. And even the very hairs of your head are all numbered. So do not be afraid; you are worth more than many sparrows.","Matthew 10:29-31"),
("storm","head","In the storm","Mark 4 · Matthew 14"),
("storm","line","After He calmed the wind and the waves, to disciples who had been sure they would drown:",None),
("storm","verse","“Why are you so afraid?” He asked. “Do you still have no faith?”","Mark 4:40"),
("water","line","Another night, on the same sea, walking toward them across the water:",None),
("water","verse","But Jesus spoke up at once: “Take courage! It is I. Do not be afraid.”","Matthew 14:27"),
("jairus","head","At a sickbed","Mark 5"),
("jairus","line","To a father whose little girl had just been reported dead:",None),
("jairus","verse","But Jesus overheard their conversation and said to Jairus, “Do not be afraid; just believe.”","Mark 5:36"),
("transfig","line","On a mountain, to three disciples face down on the ground in terror:",None),
("transfig","verse","Then Jesus came over and touched them. “Get up,” He said. “Do not be afraid.”","Matthew 17:7"),
("martha","head","At a dinner table","Luke 10"),
("martha","line","In a friend's home, to a woman rushing around trying to get everything done:",None),
("martha","verse","“Martha, Martha,” the Lord replied, “you are worried and upset about many things. But only one thing is necessary. Mary has chosen the good portion, and it will not be taken away from her.”","Luke 10:41-42"),
("feet","head","The night before the cross","John 14 · John 16"),
("feet","line","The night before He died, knowing exactly what was coming, Jesus said this to His friends:",None),
("feet","verse","“Do not let your hearts be troubled. You believe in God; believe in Me as well.","John 14:1"),
("feet","verse","Peace I leave with you; My peace I give to you. I do not give to you as the world gives. Do not let your hearts be troubled; do not be afraid.","John 14:27"),
("feet","verse","I have told you these things so that in Me you may have peace. In the world you will have tribulation. But take courage; I have overcome the world!”","John 16:33"),
("tomb","head","After the tomb was empty","Matthew 28 · Revelation 1"),
("tomb","line","On the morning He rose, to the women running from the empty tomb:",None),
("tomb","verse","“Do not be afraid,” said Jesus. “Go and tell My brothers to go to Galilee. There they will see Me.”","Matthew 28:10"),
("patmos","line","And years later, to John on the island of Patmos, who had fallen at His feet like a dead man:",None),
("patmos","verse","But He placed His right hand on me and said, “Do not be afraid. I am the First and the Last, the Living One. I was dead, and behold, now I am alive forever and ever! And I hold the keys of Death and of Hades.","Revelation 1:17-18"),
("children","line","On a hillside. In a storm. At a sickbed. At a dinner table. The night before the cross, and after the tomb was empty. Again and again, Jesus said the same thing: do not be afraid. Whatever you're carrying today, those words are still His.",None),
("pxh/14024555","line","If this helped, save it for the next anxious night, and send it to someone who needs it. Tell us in the comments which of His words you needed most today. And subscribe for the Bible stories you heard as a kid, told for adults.",None),
]
S=[]
for img,kind,text,ref in B:
    path = img+".jpg" if img.startswith("pxh/") else P(img)
    fit = not img.startswith("pxh/")
    if kind=="title": S.append(dict(img=path,fit=fit,bright=0.95,card=dict(kicker="God No Filter",title=text,body=ref),dur=5,fade=0.8))
    elif kind=="head": S.append(dict(img=path,fit=fit,bright=0.95,card=dict(kicker=ref,title=text.upper()),dur=3.5,fade=0.8))
    elif kind=="line": S.append(dict(img=path,fit=fit,bright=0.95,card=dict(style="lower",body=text,kicker="Where He was"),say=text,hold=0.8,fade=0.5))
    else: S.append(dict(img=path,fit=fit,bright=0.95,card=dict(style="lower",ref=ref,body=text),say=text,hold=2.0,fade=0.5,verse=(text,ref)))
S[1]["card"]["kicker"]=""; S[-1]["card"]["kicker"]=""; S[-2]["card"]["kicker"]=""
json.dump(dict(id="lf_2026-12-09_jesusfear",voice="am_michael",speed=0.9,music_db=-21,seed=31,default_img=P("children"),segments=S),open("woj/spec.json","w"),indent=1)
print(len(S))
