import json, os, urllib.parse, urllib.request

API = os.getenv("WARERA_API") or "https://apidev.warera.io/trpc"
TOPIC = os.environ["NTFY_TOPIC"]
KEY = os.getenv("WARERA_API_KEY")
COUNTRY = "australia"
SEEN_FILE = "seen.json"

def call(name, params):
    url = f"{API}/{name}?input={urllib.parse.quote(json.dumps(params))}"
    headers = {"User-Agent": "warera-alert"}
    if KEY:
        headers["X-API-Key"] = KEY
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)["result"]["data"]

def notify(text, link=None):
    headers = {"Title": "WarEra: Australia", "Priority": "urgent", "Tags": "rotating_light"}
    if link:
        headers["Click"] = link
    req = urllib.request.Request(f"https://ntfy.sh/{TOPIC}", data=text.encode(), headers=headers)
    urllib.request.urlopen(req, timeout=30).close()

def main():
    if os.getenv("TEST") == "true":
        notify("Test: notifications work")
    countries = call("country.getAllCountries", {})
    aus = next(c["_id"] for c in countries if c["name"].lower() == COUNTRY)
    data = call("battle.getBattles", {"countryId": aus, "isActive": True, "limit": 100})
    try:
        with open(SEEN_FILE) as f:
            seen = set(json.load(f))
    except (OSError, ValueError):
        seen = set()
    for b in data["items"]:
        # only battles where Australia is the defender
        if aus not in json.dumps(b.get("defender", {})) or b["_id"] in seen:
            continue
        notify("Australia is under attack!", f"https://dev.warera.io/battle/{b['_id']}")
        seen.add(b["_id"])
    with open(SEEN_FILE, "w") as f:
        json.dump(sorted(seen), f)

if __name__ == "__main__":
    main()
