import json, bsb
V = []
def single(id, vid, ref, text, note, label, say0, voiced=True, **k):
    V.append(dict(id=id, vid=vid, voiced=voiced, slides=[dict(kind="verse", ref=ref, text=text, note=note, label=label, say=[say0, text.replace("...", ""), note])], **k))
single("h_2026-12-31_10am_1sam712", 29985660, "1 Samuel 7:12", "...Thus far the LORD has helped us.", "You made it here. He helped.", "A VERSE FOR THE LAST DAY OF THE YEAR", "A verse for the last day of the year.", seed=32, slow=1.6, gm=1.2)
single("h_2026-12-31_noon_ps9012", 27590116, "Psalm 90:12", "So teach us to number our days, that we may present a heart of wisdom.", "Days. Not just years.", "BEFORE THE COUNTDOWN TONIGHT", "Before the countdown tonight.", seed=33, gm=1.1)
single("h_2026-12-31_pm_ps3115", 5155396, "Psalm 31:15", "My times are in Your hands...", "This year. And the next one.", "NEW YEAR'S EVE. READ THIS TONIGHT", "For New Year's Eve.", seed=34, slow=1.6, gm=1.1)
single("h_2027-01-01_10am_gen11", 28780239, "Genesis 1:1", "In the beginning God created the heavens and the earth.", "Start where the Bible starts.", "YOUR FIRST VERSE OF THE YEAR", "Your first verse of the year.", seed=35, slow=1.2, br=-0.12)
single("h_2027-01-01_noon_dt318", 35256355, "Deuteronomy 31:8", "The LORD Himself goes before you; He will be with you. He will never leave you nor forsake you...", "He's already there.", "NOT SURE WHAT THIS YEAR HOLDS?", "If you don't know what this year holds.", seed=36, br=-0.32, gm=0.95)
single("h_2027-01-01_pm_ex3314", 35461866, "Exodus 33:14", "...My Presence will go with you, and I will give you rest.", "You're not starting it alone.", "FIRST NIGHT OF THE YEAR. READ THIS", "", voiced=False, secs=10, seed=37, slow=1.5, gm=1.3)
bad = 0
for v in V:
    for s in v["slides"]:
        s["say"] = [x.replace("LORD", "Lord") for x in s["say"] if x]
        ok, p, full = bsb.check(s["text"], s["ref"])
        if not ok: bad += 1; print("FAIL", v["id"], p, "||", full)
json.dump(V, open("verse_specs.json", "w"), ensure_ascii=False, indent=1); print("BAD", bad, len(V))
