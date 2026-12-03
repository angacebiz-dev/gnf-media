import json
IM=["pxh/14024555.jpg","pxh/16672664.jpg","pxh/10685969.jpg","pxh/29286043.jpg","pxh/16130589.jpg","pxh/32709583.jpg","pxh/1431822.jpg","pxh/2792077.jpg","pxh/6195987.jpg","pxh/17026767.jpg","pxh/15801645.jpg","pxh/1659689.jpg","pxh/37183183.jpg","pxh/9539256.jpg","pxh/31785162.jpg","pxh/33829194.jpg","px/7626143.jpg"]
L=[ # (kind, text, ref, extra hold)
("title","Morning Prayer","Start your day with God",None,1.5),
("line","Before your day starts pulling at you, take a few minutes with God. Pray along with me. Say the words out loud, or just in your heart.",None,None,1.5),
("line","Take a slow breath in. And let it out.",None,None,5),
("verse","Because of the loving devotion of the LORD we are not consumed, for His mercies never fail. They are new every morning; great is Your faithfulness!","Lamentations 3:22-23",None,2),
("head","Thank You",None,None,1),
("line","Lord, thank You for this morning. I didn't earn it. You gave it.",None,None,2.5),
("line","Thank You that Your mercies are new today, even after yesterday.",None,None,2.5),
("line","Thank You for breath in my lungs, for the people in my life, and for the things I usually forget to thank You for.",None,None,3),
("verse","This is the day that the LORD has made; we will rejoice and be glad in it.","Psalm 118:24",None,2),
("head","I give You this day",None,None,1),
("line","Father, I give You this day before it begins. My plans, my schedule, the things I'm dreading, and the things I'm hoping for.",None,None,3),
("line","Go ahead of me. Wherever I'm going today, You're already there.",None,None,2.5),
("verse","Let me hear Your loving devotion in the morning, for I have put my trust in You. Teach me the way I should walk, for to You I lift up my soul.","Psalm 143:8",None,2),
("head","When I'm tired",None,None,1),
("line","Lord, some of us woke up tired. Not just in our bodies, but in our hearts.",None,None,2.5),
("line","You know what kept me up. You know what I'm carrying into today.",None,None,2.5),
("line","Give me strength for this day. Not for the whole week. Just for today.",None,None,3),
("verse","But those who wait upon the LORD will renew their strength; they will mount up with wings like eagles; they will run and not grow weary, they will walk and not faint.","Isaiah 40:31",None,2),
("head","What I'm worried about",None,None,1),
("line","I bring You what's worrying me this morning.",None,None,1.5),
("pause","Take a moment and name it to Him.",None,None,9),
("line","I don't have to carry this alone. You told me to give it to You, because You care for me.",None,None,2.5),
("verse","Cast all your anxiety on Him, because He cares for you.","1 Peter 5:7",None,2),
("verse","Therefore do not worry about tomorrow, for tomorrow will worry about itself. Today has enough trouble of its own.","Matthew 6:34",None,2),
("verse","Be anxious for nothing, but in everything, by prayer and petition, with thanksgiving, present your requests to God. And the peace of God, which surpasses all understanding, will guard your hearts and your minds in Christ Jesus.","Philippians 4:6-7",None,3),
("head","The people I love",None,None,1),
("line","Lord, I pray for the people I love. The ones I'll see today, and the ones I can't.",None,None,2.5),
("line","For anyone in my family who is hurting, sick, or far from You, draw them close to You today.",None,None,3),
("pause","Bring their names to Him now.",None,None,9),
("line","And for the person I find hard to love, give me patience and kindness today.",None,None,3),
("head","Today",None,None,1),
("line","Help me be kind today. Help me work honestly, listen well, and be the same person when no one is watching.",None,None,3),
("verse","May the words of my mouth and the meditation of my heart be pleasing in Your sight, O LORD, my Rock and my Redeemer.","Psalm 19:14",None,2),
("head","For my work",None,None,1),
("line","Lord, bless the work of my hands today. Whether it's a job site, an office, a classroom, or my own home.",None,None,2.5),
("line","Give me patience with the people I work with, and help me do my work well, as if I'm doing it for You.",None,None,2.5),
("verse","Whatever you do, work at it with your whole being, as for the Lord and not for men,","Colossians 3:23",None,2),
("head","The ones far from You",None,None,1),
("line","Lord, I pray for the people I know who don't know You, or who walked away. Don't let them go.",None,None,2.5),
("line","And if that's me this morning, if I've drifted, here I am. I'm coming back.",None,None,3),
("verse","Draw near to God, and He will draw near to you.","James 4:8",None,3),
("head","Psalm 23, slowly",None,None,1),
("verse","The LORD is my shepherd; I shall not want.","Psalm 23:1",None,3),
("verse","He makes me lie down in green pastures; He leads me beside quiet waters.","Psalm 23:2",None,3),
("verse","He restores my soul; He guides me in the paths of righteousness for the sake of His name.","Psalm 23:3",None,3),
("verse","Even though I walk through the valley of the shadow of death, I will fear no evil, for You are with me; Your rod and Your staff, they comfort me.","Psalm 23:4",None,3),
("verse","You prepare a table before me in the presence of my enemies. You anoint my head with oil; my cup overflows.","Psalm 23:5",None,3),
("verse","Surely goodness and mercy will follow me all the days of my life, and I will dwell in the house of the LORD forever.","Psalm 23:6",None,4),
("line","Whatever this day brings, good or hard, I'm not walking into it alone. You are with me.",None,None,3),
("line","In Jesus' name. Amen.",None,None,4),
("head","A blessing for your day",None,None,1),
("verse","May the LORD bless you and keep you; may the LORD cause His face to shine upon you and be gracious to you; may the LORD lift up His countenance toward you and give you peace.","Numbers 6:24-26",None,4),
("line","If this helped you, save it and come back tomorrow morning. Type Amen in the comments, or tell us what you're bringing to God today. And subscribe for the Bible stories you heard as a kid, told for adults.",None,None,3),
]
S=[]; i=0
for kind,text,ref,_,hold in L:
    img=IM[i%len(IM)]; i+=1
    if kind=="title": S.append(dict(img=img,bright=0.9,card=dict(kicker="God No Filter",title="MORNING PRAYER",body=ref),say=None,dur=5,fade=0.8))
    elif kind=="head": S.append(dict(img=img,bright=0.9,card=dict(kicker=text,title="",style="center"),dur=3.5,fade=0.8))
    elif kind=="verse": S.append(dict(img=img,bright=0.9,card=dict(style="lower",ref=ref,body=text),say=text,hold=hold,fade=0.6,verse=(text,ref)))
    elif kind=="pause": S.append(dict(img=img,bright=0.9,card=dict(style="lower",kicker="Pause and pray",body=text),say=text,hold=hold,fade=0.6))
    else: S.append(dict(img=img,bright=0.9,card=dict(style="lower",body=text),say=text,hold=hold,fade=0.6))
# Head cards: big kicker only -> use title text instead
for s in S:
    if s["card"].get("title")=="" : s["card"]={"title":s["card"]["kicker"].upper()}
json.dump(dict(id="lf_2026-12-07_morningprayer",voice="am_michael",speed=0.86,music_db=-19,seed=21,default_img=IM[0],segments=S),open("prayer/spec.json","w"),indent=1)
print(len(S))
