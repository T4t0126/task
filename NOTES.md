# Notes

**What broke (3 bugs in `jobfeed/feed.py`):**
1. `min_years` took the "last" number (`nums[-1]`), so "0-2 yrs" judged as 2 yrs and freshers vanished.
2. `normalize_city` looked up aliases case-sensitively, so "Bangalore" missed the "Bengaluru" alias.
3. `dedupe` keyed on raw fields, so case variants ("DATA ANALYST"/"pune") counted as different posts.

**What I changed:** `nums[0]` (lowest number wins); lowercase before alias lookup; dedupe key now lower-cased and  alias-normalised city (URL/tracking params never in the key). Added `search(jobs, city=None, role_contains=None, fresher_only=True)` — dedupe + normalise + filter + newest-first — served by Flask `app.py` at `GET /jobs?city=Pune&q=analyst`. Also built `index.html` (mobile-first, city filter + search box over `data/jobs.json`, cleaning logic mirrored from `feed.py`; both yield 164 fresher jobs) and also we could build this using other programming languages or frameworks if needed.

**Threw away:** nothing — no tests edited, all original function names kept. Backend not deployed (since there is no cloud credentials in this environment); run locally with `python app.py`. Frontend deploys via vercel or any other platform once I push.
