"""MODE=iapcheck: shows why in-app purchases can't go to review (full associated errors) and each purchase's details.
Tries to send each READY_TO_SUBMIT purchase to review again (they then go with the version under review)."""
import json

def run(m):
    say, call, get, APP = m.say, m.call, m.get, m.APP
    say("# IAP CHECK")
    for p in (get(f"/v1/apps/{APP}/inAppPurchasesV2?limit=50") or {}).get("data") or []:
        a = p["attributes"]; say(f"## {a['productId']} {a['state']}")
        s, j = call("POST", "/v1/inAppPurchaseSubmissions", {"data": {"type": "inAppPurchaseSubmissions", "relationships": {
                    "inAppPurchaseV2": {"data": {"type": "inAppPurchases", "id": p["id"]}}}}}, quiet=True)
        say("  submit:", s)
        if s != 201: say("  errors:", json.dumps(j.get("errors"), indent=1)[:3000])
    rs = get(f"/v1/reviewSubmissions?filter[app]={APP}")
    for s in (rs or {}).get("data", []): say("submission", s["id"], json.dumps(s["attributes"]))
    say("# END IAP CHECK")

def cancel(m):
    """MODE=cancel: takes this game's waiting review submission back out of App Review (so purchases can be added)."""
    say, call, get, APP = m.say, m.call, m.get, m.APP
    say("# CANCEL")
    for s in (get(f"/v1/reviewSubmissions?filter[app]={APP}&filter[state]=WAITING_FOR_REVIEW") or {}).get("data") or []:
        st, j = call("PATCH", f"/v1/reviewSubmissions/{s['id']}", {"data": {"type": "reviewSubmissions", "id": s["id"], "attributes": {"canceled": True}}})
        say("- cancel", s["id"], st, "" if st == 200 else json.dumps(j)[:800])
    for s in (get(f"/v1/reviewSubmissions?filter[app]={APP}") or {}).get("data") or []: say("submission", s["id"], json.dumps(s["attributes"]))
    say("# END CANCEL")
