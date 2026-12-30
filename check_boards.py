#!/usr/bin/env python3
"""Read-only: list marketing/GTM jobs open to India/NCR on public company job boards.
Usage: python3 check_boards.py          (prints only jobs not seen before, then remembers them)
       python3 check_boards.py --all    (prints every match, remembers nothing)
Add a company: put its slug in BOARDS below."""
import json, re, sys, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
BOARDS = {
 "greenhouse": "mongodb salesloft cognism zoominfo descript heygen storyblocks gitlab druva hackerrank "
   " groww rubrik cloudflare databricks stripe airtable intercom twilio okta elastic".split(),
 "ashby": "lemlist apollo unify artisan fullenrich claylabs opusclip synthesia elevenlabs passionfroot sparkle circle "
   "thinkific mux restream singular atlan composio supabase notion ramp ".split(),
 "lever": "outreach meesho cred mindtickle hevodata ".split(),
}
TITLE = re.compile(r"marketing|marketer|growth|demand gen|\bgtm\b|go.to.market|content|youtube|webinar|\baeo\b|\bgeo\b|community|outbound", re.I)
NOT = re.compile(r"engineer|developer|scientist|account executive|account manager|designer|intern\b|program manager|talent community|counsel|recruit|product manager|sales development|software|analyst|content moderat", re.I)
PLACE = re.compile(r"gurugram|gurgaon|noida|delhi|\bncr\b|faridabad|remote[^a-z]*india|india[^a-z]*remote|^\s*india\s*$|worldwide|anywhere|remote[^a-z]*apac", re.I)
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".boards_seen.json")
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25))
def load(a):
    kind, s = a
    try:
        if kind == "greenhouse":
            r = [(j["title"], j["location"]["name"], j["absolute_url"], j.get("first_published") or j["updated_at"]) for j in get(f"https://boards-api.greenhouse.io/v1/boards/{s}/jobs")["jobs"]]
        elif kind == "ashby":
            r = [(j["title"], " / ".join([j.get("location") or ""] + [x.get("location", "") for x in j.get("secondaryLocations") or []]) + (" (remote)" if j.get("isRemote") else ""), j["jobUrl"], j.get("publishedAt") or "") for j in get(f"https://api.ashbyhq.com/posting-api/job-board/{s}")["jobs"]]
        else:
            r = [(j["text"], (j["categories"].get("location") or "") + " " + (j.get("workplaceType") or ""), j["hostedUrl"], "") for j in get(f"https://api.lever.co/v0/postings/{s}?mode=json")]
        return s, r, None
    except Exception as e:
        return s, [], str(e)[:60]
def place_ok(l):
    return any(PLACE.search(p) for p in re.split(r"[/;|]", l)) or ("india" in l.lower() and "remote" in l.lower())
allj = "--all" in sys.argv
seen = set(json.load(open(STATE))) if os.path.exists(STATE) else set()
found, bad, total = [], [], 0
with ThreadPoolExecutor(12) as ex:
    for s, jobs, err in ex.map(load, [(k, s) for k, v in BOARDS.items() for s in v]):
        total += len(jobs)
        if err: bad.append(f"{s} ({err})")
        found += [(s,) + j for j in jobs if TITLE.search(j[0]) and not NOT.search(j[0]) and place_ok(j[1])]
new = [f for f in found if allj or f[3] not in seen]
for f in sorted(new, key=lambda x: x[4], reverse=True):
    print(f"{f[0]} | {f[1]} | {f[2].strip()} | posted {f[4][:10] or 'unknown'} | {f[3]}")
print(f"-- {len(new)} to review, {len(found)} matches, {total} jobs read. Boards not readable: {', '.join(bad) or 'none'}")
if not allj:
    json.dump(sorted(seen | {f[3] for f in found}), open(STATE, "w"))
