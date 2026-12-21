"""MODE=submit: sends this game's prepared App Store version, with its in-app purchases, to App Review.
Only run it after Joseph has said to submit (he presses nothing else). It checks the attached build first."""
import json

def run(m):
    say, call, get, CFG, APP = m.say, m.call, m.get, m.CFG, m.APP
    say("# SUBMIT LOG")
    vers = get(f"/v1/apps/{APP}/appStoreVersions?filter[appStoreState]=PREPARE_FOR_SUBMISSION,DEVELOPER_REJECTED,REJECTED,METADATA_REJECTED")
    if not vers or not vers["data"]: say("!! no editable version, nothing submitted"); return
    v = vers[0] if isinstance(vers, list) else vers["data"][0]; vid = v["id"]
    say("- version", v["attributes"]["versionString"], v["attributes"]["appStoreState"])
    b = (get(f"/v1/appStoreVersions/{vid}/build") or {}).get("data")
    if not b: say("!! no build attached, nothing submitted"); return
    ba = b["attributes"]; say("- build", ba.get("version"), ba.get("processingState"), "expired" if ba.get("expired") else "not expired")
    if ba.get("expired") or ba.get("processingState") != "VALID": say("!! build not usable, nothing submitted"); return
    # reuse an open submission or make one
    subs = (get(f"/v1/reviewSubmissions?filter[app]={APP}&filter[state]=READY_FOR_REVIEW,UNRESOLVED_ISSUES") or {}).get("data") or []
    if subs:
        sid = subs[0]["id"]; say("- reusing review submission", sid, subs[0]["attributes"]["state"])
    else:
        s, j = call("POST", "/v1/reviewSubmissions", {"data": {"type": "reviewSubmissions", "attributes": {"platform": "IOS"},
                    "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})
        if s != 201: say("!! could not create review submission"); return
        sid = j["data"]["id"]; say("- review submission created", sid)
    items = (get(f"/v1/reviewSubmissions/{sid}/items?include=appStoreVersion") or {}).get("data") or []
    if not any((it["relationships"].get("appStoreVersion", {}).get("data") or {}).get("id") == vid for it in items):
        s, j = call("POST", "/v1/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems", "relationships": {
                    "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": sid}},
                    "appStoreVersion": {"data": {"type": "appStoreVersions", "id": vid}}}}})
        say("- version added to submission:", s)
        if s != 201: say("  error:", json.dumps(j)[:1500]); say("!! not submitted"); return
    # in-app purchases go to review with this first version
    for p in (get(f"/v1/apps/{APP}/inAppPurchasesV2?limit=50") or {}).get("data") or []:
        st = p["attributes"]["state"]
        if st == "READY_TO_SUBMIT":
            s, j = call("POST", "/v1/inAppPurchaseSubmissions", {"data": {"type": "inAppPurchaseSubmissions", "relationships": {
                        "inAppPurchaseV2": {"data": {"type": "inAppPurchases", "id": p["id"]}}}}})
            say(f"- IAP {p['attributes']['productId']} submitted with version:", s, "" if s == 201 else json.dumps(j)[:400])
        else:
            say(f"- IAP {p['attributes']['productId']} state {st} (left as is)")
    s, j = call("PATCH", f"/v1/reviewSubmissions/{sid}", {"data": {"type": "reviewSubmissions", "id": sid, "attributes": {"submitted": True}}})
    say("- SUBMITTED FOR APP REVIEW:" if s == 200 else "!! submit refused:", s, "" if s == 200 else json.dumps(j)[:2000])
    say("- submission now:", json.dumps((get(f"/v1/reviewSubmissions/{sid}") or {}).get("data", {}).get("attributes")))
    say("# END SUBMIT")
