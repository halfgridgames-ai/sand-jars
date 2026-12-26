#!/usr/bin/env python3
"""App Store Connect store-page helper for Half Grid Games.

MODE=read  writes a full report of what exists in App Store Connect for this app.
MODE=fill  fills in the store page from .github/asc-store/store.json (never submits for review).
The report is written to asc-report.md (the workflow commits it to the asc-report branch).
"""
import json, os, sys, time, hashlib, glob
import jwt, requests

API = "https://api.appstoreconnect.apple.com"
KEY_ID = os.environ["ASC_KEY_ID"]; ISSUER = os.environ["ASC_ISSUER_ID"]; P8 = os.environ["ASC_KEY_P8"]
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "store.json")))
APP = CFG["app_id"]
MODE = os.environ.get("MODE", "read")
OUT = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.append(s)

def tok():
    now = int(time.time())
    return jwt.encode({"iss": ISSUER, "iat": now, "exp": now + 1000, "aud": "appstoreconnect-v1"}, P8,
                      algorithm="ES256", headers={"kid": KEY_ID, "typ": "JWT"})

def call(method, path, body=None, ok=(200, 201, 204), quiet=False):
    url = path if path.startswith("http") else API + path
    for i in range(3):
        r = requests.request(method, url, headers={"Authorization": "Bearer " + tok(), "Content-Type": "application/json"}, json=body, timeout=60)
        if r.status_code not in (429, 500, 502, 503): break
        time.sleep(5)
    try: j = r.json()
    except Exception: j = {}
    if r.status_code not in ok and not quiet:
        errs = "; ".join(f"{e.get('title')}: {e.get('detail')}" for e in j.get("errors", [])) or r.text[:300]
        say(f"  !! {method} {path.split('?')[0]} -> {r.status_code} {errs}")
    return r.status_code, j

def get(path):
    s, j = call("GET", path, quiet=True)
    if s != 200:
        errs = "; ".join(f"{e.get('title')}: {e.get('detail')}" for e in j.get("errors", []))
        say(f"  (GET {path.split('?')[0]} -> {s} {errs})")
        return None
    return j

def attrs(o, keys=None):
    a = o.get("attributes", {})
    return {k: a.get(k) for k in (keys or a.keys())}

# ---------------------------------------------------------------- read
def report():
    say(f"# App Store Connect report: {CFG['name']} ({APP})  mode={MODE}  {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}")
    app = get(f"/v1/apps/{APP}")
    if not app: return
    say("## App"); say(json.dumps(attrs(app["data"]), indent=1))
    infos = get(f"/v1/apps/{APP}/appInfos?include=primaryCategory,secondaryCategory,primarySubcategoryOne")
    say("## App infos")
    for inf in (infos or {}).get("data", []):
        say(json.dumps({"id": inf["id"], **attrs(inf), "rels": {k: (v.get("data") or {}).get("id") if isinstance(v.get("data"), dict) else None for k, v in inf.get("relationships", {}).items() if k.endswith("ategory") or k.endswith("One") or k.endswith("Two")}}, indent=1))
        locs = get(f"/v1/appInfos/{inf['id']}/appInfoLocalizations")
        for l in (locs or {}).get("data", []): say("  infoLoc", l["id"], json.dumps(attrs(l)))
        ard = get(f"/v1/appInfos/{inf['id']}/ageRatingDeclaration")
        if ard: say("  ageRating", ard["data"]["id"], json.dumps(attrs(ard["data"])))
    say("## Versions")
    vers = get(f"/v1/apps/{APP}/appStoreVersions?limit=10")
    for v in (vers or {}).get("data", []):
        say(json.dumps({"id": v["id"], **attrs(v)}))
        b = get(f"/v1/appStoreVersions/{v['id']}/build")
        say("  build:", json.dumps((b or {}).get("data") and {"id": b["data"]["id"], **attrs(b["data"], ["version", "processingState", "uploadedDate"])}))
        locs = get(f"/v1/appStoreVersions/{v['id']}/appStoreVersionLocalizations")
        for l in (locs or {}).get("data", []):
            a = attrs(l); a["description"] = (a.get("description") or "")[:80]
            say("  versionLoc", l["id"], json.dumps(a))
            sets = get(f"/v1/appStoreVersionLocalizations/{l['id']}/appScreenshotSets?include=appScreenshots")
            for st in (sets or {}).get("data", []):
                n = len(st.get("relationships", {}).get("appScreenshots", {}).get("data", []) or [])
                say("    shots", st["attributes"]["screenshotDisplayType"], n)
        rd = get(f"/v1/appStoreVersions/{v['id']}/appStoreReviewDetail")
        say("  reviewDetail:", json.dumps((rd or {}).get("data") and {"id": rd["data"]["id"], **attrs(rd["data"])}))
    say("## Builds")
    bl = get(f"/v1/builds?filter[app]={APP}&sort=-uploadedDate&limit=8&include=preReleaseVersion")
    pre = {p["id"]: p["attributes"]["version"] for p in (bl or {}).get("included", [])}
    for b in (bl or {}).get("data", []):
        pv = pre.get((b["relationships"]["preReleaseVersion"].get("data") or {}).get("id"))
        say(json.dumps({"id": b["id"], "short": pv, **attrs(b, ["version", "processingState", "uploadedDate", "expired", "usesNonExemptEncryption"])}))
    say("## Pricing / availability")
    ps = get(f"/v1/apps/{APP}/appPriceSchedule?include=baseTerritory,manualPrices")
    say("priceSchedule:", json.dumps(ps and {"base": (ps["data"]["relationships"].get("baseTerritory", {}).get("data") or {}).get("id"), "manual": len((ps["data"]["relationships"].get("manualPrices", {}) or {}).get("data") or [])}))
    av = get(f"/v1/apps/{APP}/appAvailabilityV2")
    say("availability:", json.dumps(av and {"id": av["data"]["id"], **attrs(av["data"])}))
    if av:
        t = get(f"/v2/appAvailabilities/{av['data']['id']}/territoryAvailabilities?limit=200")
        if t: say("  territories available:", sum(1 for x in t["data"] if x["attributes"].get("available")), "of", len(t["data"]))
    say("## In-app purchases")
    iaps = get(f"/v1/apps/{APP}/inAppPurchasesV2?limit=50")
    for p in (iaps or {}).get("data", []):
        say(json.dumps({"id": p["id"], **attrs(p, ["productId", "name", "inAppPurchaseType", "state"])}))
    say("## TestFlight groups")
    bg = get(f"/v1/apps/{APP}/betaGroups?limit=20")
    for g in (bg or {}).get("data", []):
        say(json.dumps({"id": g["id"], **attrs(g, ["name", "isInternalGroup", "publicLinkEnabled", "publicLink", "publicLinkLimit"])}))
        bb = get(f"/v1/betaGroups/{g['id']}/builds?limit=5")
        say("  builds:", [x["attributes"]["version"] for x in (bb or {}).get("data", [])])
    for b in (get(f"/v1/builds?filter[app]={APP}&sort=-uploadedDate&limit=3&include=buildBetaDetail") or {}).get("included", []):
        say("  betaDetail", b["id"], json.dumps(attrs(b)))
    say("## Review submissions")
    rs = get(f"/v1/reviewSubmissions?filter[app]={APP}")
    for s in (rs or {}).get("data", []): say(json.dumps({"id": s["id"], **attrs(s)}))
    for ref in CFG.get("ref_apps", []):
        say(f"## Reference app {ref} review detail")
        vers = get(f"/v1/apps/{ref}/appStoreVersions?limit=1")
        for v in (vers or {}).get("data", []):
            rd = get(f"/v1/appStoreVersions/{v['id']}/appStoreReviewDetail")
            if rd: say(json.dumps(attrs(rd["data"], ["contactFirstName", "contactLastName", "contactEmail", "contactPhone", "demoAccountRequired"])))
            say("copyright:", v["attributes"].get("copyright"))

if __name__ == "__main__":
    if MODE == "beta":
        import asc_beta; asc_beta.run(sys.modules[__name__])
    if MODE == "cancel":
        import asc_iapcheck; asc_iapcheck.cancel(sys.modules[__name__])
    if MODE == "iapcheck":
        import asc_iapcheck; asc_iapcheck.run(sys.modules[__name__])
    if MODE == "submit":
        import asc_submit; asc_submit.run(sys.modules[__name__])
    if MODE == "iapshots":
        os.environ["IAP_RESHOOT"] = "1"; import asc_fill; asc_fill.run(sys.modules[__name__])
    if MODE == "fill":
        import asc_fill; asc_fill.run(sys.modules[__name__])
    report()
    open(os.environ.get("REPORT", "asc-report.md"), "w").write("\n".join(OUT) + "\n")
