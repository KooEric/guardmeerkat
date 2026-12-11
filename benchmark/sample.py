#!/usr/bin/env python3
"""How the run-2 sample was drawn (see NOTES.md). Needs the `gh` CLI.

Step 1 lists every public TypeScript repo matching "supabase" created on 30 seeded-random
days; step 2 draws 400 of them at random. Output: population.json, repos.txt."""
import datetime, json, random, subprocess, sys, time
random.seed(20261211)
start = datetime.date(2026,6,1); days = [(start+datetime.timedelta(d)).isoformat() for d in range(183)]
picked = sorted(random.sample(days, 30))
seen = {}
for day in picked:
    for page in (1,2):
        for attempt in range(4):
            p = subprocess.run(["gh","api","-X","GET","search/repositories","-f",f"q=supabase language:TypeScript fork:false created:{day}","-f","per_page=100","-f",f"page={page}"],capture_output=True,text=True)
            if p.returncode==0: break
            time.sleep(20*(attempt+1))
        else:
            print("fail",day,page,p.stderr[:200],file=sys.stderr); break
        d = json.loads(p.stdout)
        for it in d["items"]:
            seen[it["full_name"]] = {"size":it["size"],"stars":it["stargazers_count"],"day":day}
        if len(d["items"])<100: break
        time.sleep(3)
    print(day, len(seen), file=sys.stderr); time.sleep(3)
json.dump({"days":picked,"repos":seen}, open("population.json","w"))

# --- step 2: the sample
p = json.load(open("population.json"))["repos"]
elig = sorted(r for r,v in p.items() if 50 <= v["size"] <= 200000)
random.seed(20261211)
s = random.sample(elig, 400)
open("repos.txt","w").write("\n".join(s)+"\n")
print(len(p), len(elig), len(s))
