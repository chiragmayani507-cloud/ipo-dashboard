import os, json, time, datetime, urllib.request, urllib.parse
KEY = os.environ["IPO_API_KEY"]
KEEP = ["name","symbol","type","priceRange","startDate","endDate","listingDate","minQty","issueSize"]  # GMP nahi lete

def get(status, page):
    q = urllib.parse.urlencode({"status": status, "page": page, "limit": 1})
    req = urllib.request.Request("https://api.ipoalerts.in/ipos?" + q,
                                 headers={"x-api-key": KEY, "User-Agent": "ipo-dashboard"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

out, calls = {}, 0
for status, cap in [("open", 8), ("upcoming", 10), ("closed", 6)]:  # free limit 25/din
    rows, seen = [], set()
    for page in range(1, cap + 1):
        calls += 1
        ipos = get(status, page).get("ipos", [])
        time.sleep(11)  # 6 request/minute se kam
        new = [i for i in ipos if i.get("name") not in seen]
        if not new: break
        if calls == 1: print("API fields:", list(new[0]))
        for i in new:
            seen.add(i.get("name")); rows.append({k: i.get(k) for k in KEEP})
    out[status] = rows
out["updated"] = datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %Y %H:%M UTC")
with open("data.json", "w") as f: json.dump(out, f, indent=1)
print("calls:", calls, {k: len(v) for k, v in out.items() if k != "updated"})
