"""MODE=beta: make an external TestFlight group with a public link, add the store version's build,
fill the beta test info and send that build to Apple's TestFlight beta review. Never touches App Store review."""
import json

def run(m):
    say, call, get, CFG, APP = m.say, m.call, m.get, m.CFG, m.APP
    say("# BETA LOG")
    r = CFG["review"]
    # beta app localization (description + feedback email)
    locs = get(f"/v1/apps/{APP}/betaAppLocalizations")["data"]
    attrs = {"feedbackEmail": "halfgridgames@gmail.com", "description": CFG["promo"], "marketingUrl": CFG["support_url"], "privacyPolicyUrl": CFG["privacy_url"]}
    if locs:
        s, _ = call("PATCH", f"/v1/betaAppLocalizations/{locs[0]['id']}", {"data": {"type": "betaAppLocalizations", "id": locs[0]["id"], "attributes": attrs}})
    else:
        s, _ = call("POST", "/v1/betaAppLocalizations", {"data": {"type": "betaAppLocalizations", "attributes": {"locale": "en-GB", **attrs},
                    "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})
    say("- beta test info:", s)
    # beta review contact
    brd = get(f"/v1/apps/{APP}/betaAppReviewDetail")["data"]
    s, _ = call("PATCH", f"/v1/betaAppReviewDetails/{brd['id']}", {"data": {"type": "betaAppReviewDetails", "id": brd["id"], "attributes": {
                "contactFirstName": r["contactFirstName"], "contactLastName": r["contactLastName"], "contactEmail": r["contactEmail"],
                "contactPhone": r["contactPhone"], "demoAccountRequired": False, "notes": r["notes"]}}})
    say("- beta review contact:", s)
    # build = newest valid build of the store version
    b = get(f"/v1/builds?filter[app]={APP}&filter[preReleaseVersion.version]={CFG['version']}&filter[processingState]=VALID&sort=-uploadedDate&limit=1")["data"][0]
    bid = b["id"]; say("- build", CFG["version"], b["attributes"]["version"])
    bl = get(f"/v1/builds/{bid}/betaBuildLocalizations")["data"]
    wt = {"whatsNew": "Play a few levels and open the Shop. Thank you for testing!"}
    if bl:
        call("PATCH", f"/v1/betaBuildLocalizations/{bl[0]['id']}", {"data": {"type": "betaBuildLocalizations", "id": bl[0]["id"], "attributes": wt}})
    else:
        call("POST", "/v1/betaBuildLocalizations", {"data": {"type": "betaBuildLocalizations", "attributes": {"locale": "en-GB", **wt},
             "relationships": {"build": {"data": {"type": "builds", "id": bid}}}}})
    # group with public link
    groups = [g for g in get(f"/v1/apps/{APP}/betaGroups")["data"] if not g["attributes"]["isInternalGroup"]]
    g = next((x for x in groups if x["attributes"]["name"] == "Public link"), None)
    if not g:
        s, j = call("POST", "/v1/betaGroups", {"data": {"type": "betaGroups", "attributes": {"name": "Public link", "publicLinkEnabled": True, "publicLinkLimitEnabled": True, "publicLinkLimit": 10},
                    "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})
        g = j["data"]
    gid = g["id"]
    call("POST", f"/v1/betaGroups/{gid}/relationships/builds", {"data": [{"type": "builds", "id": bid}]})
    # send for beta review
    st = get(f"/v1/builds/{bid}/buildBetaDetail")["data"]["attributes"]
    say("- before:", json.dumps(st))
    if st.get("externalBuildState") == "READY_FOR_BETA_SUBMISSION":
        s, j = call("POST", "/v1/betaAppReviewSubmissions", {"data": {"type": "betaAppReviewSubmissions", "relationships": {"build": {"data": {"type": "builds", "id": bid}}}}})
        say("- sent to TestFlight beta review:", s)
        if s != 201:
            say("  full error:", json.dumps(j)[:1500])
            for path in (f"/v1/apps/{APP}/betaAppLocalizations", f"/v1/builds/{bid}/betaBuildLocalizations", f"/v1/apps/{APP}/betaAppReviewDetail",
                         f"/v1/apps/{APP}/betaLicenseAgreement", f"/v1/builds/{bid}?fields[builds]=version,usesNonExemptEncryption,processingState,expired",
                         f"/v1/betaGroups/{gid}/betaTesters?limit=5", f"/v1/betaAppReviewSubmissions?filter[build]={bid}"):
                say("  diag", path.split("?")[0], json.dumps((get(path) or {}).get("data"))[:600])
    g = get(f"/v1/betaGroups/{gid}")["data"]["attributes"]
    say("- PUBLIC LINK:", g.get("publicLink"), "enabled", g.get("publicLinkEnabled"))
    say("- after:", json.dumps(get(f"/v1/builds/{bid}/buildBetaDetail")["data"]["attributes"]))
    say("# END BETA (App Store review untouched)")
