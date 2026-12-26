"""Fills this game's App Store page from store.json. Safe to run again: it updates what exists.
It never creates a review submission and never submits anything."""
import json, os, hashlib, requests

def run(m):
    say, call, get, CFG, APP = m.say, m.call, m.get, m.CFG, m.APP
    ROOT = os.path.abspath(os.path.join(m.HERE, "..", ".."))
    say("# FILL LOG")

    def upload(create_path, rel_type, rel_id, rel_name, path, res_type):
        data = open(os.path.join(ROOT, path), "rb").read()
        s, j = call("POST", create_path, {"data": {"type": res_type, "attributes": {"fileName": os.path.basename(path), "fileSize": len(data)},
                    "relationships": {rel_name: {"data": {"type": rel_type, "id": rel_id}}}}})
        if s != 201: return False
        rid = j["data"]["id"]
        for op in j["data"]["attributes"]["uploadOperations"]:
            chunk = data[op["offset"]:op["offset"] + op["length"]]
            r = requests.request(op["method"], op["url"], headers={h["name"]: h["value"] for h in op.get("requestHeaders", [])}, data=chunk, timeout=120)
            if r.status_code >= 300: say("  !! chunk upload", r.status_code); return False
        s, _ = call("PATCH", create_path.split("?")[0] + "/" + rid, {"data": {"type": res_type, "id": rid,
                    "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
        return s == 200

    # 1. app-level: content rights
    call("PATCH", f"/v1/apps/{APP}", {"data": {"type": "apps", "id": APP, "attributes": {"contentRightsDeclaration": "DOES_NOT_USE_THIRD_PARTY_CONTENT"}}})
    say("- content rights: no third-party content")

    # 2. app info: categories, subtitle, privacy url, age rating
    infos = get(f"/v1/apps/{APP}/appInfos")["data"]
    info = next((i for i in infos if i["attributes"]["state"] != "READY_FOR_DISTRIBUTION"), infos[0])
    rels = {"primaryCategory": {"data": {"type": "appCategories", "id": "GAMES"}},
            "primarySubcategoryOne": {"data": {"type": "appCategories", "id": CFG.get("subcategory", "GAMES_PUZZLE")}},
            "primarySubcategoryTwo": {"data": {"type": "appCategories", "id": CFG.get("subcategory2", "GAMES_CASUAL")}}}
    s, _ = call("PATCH", f"/v1/appInfos/{info['id']}", {"data": {"type": "appInfos", "id": info["id"], "relationships": rels}})
    say("- categories Games >", CFG.get("subcategory", "GAMES_PUZZLE"), CFG.get("subcategory2", "GAMES_CASUAL"), ":", s)
    for l in get(f"/v1/appInfos/{info['id']}/appInfoLocalizations")["data"]:
        s, _ = call("PATCH", f"/v1/appInfoLocalizations/{l['id']}", {"data": {"type": "appInfoLocalizations", "id": l["id"],
                    "attributes": {"name": CFG["app_name"], "subtitle": CFG["subtitle"], "privacyPolicyUrl": CFG["privacy_url"]}}})
        say("- name/subtitle/privacy url:", s)
    ard = get(f"/v1/appInfos/{info['id']}/ageRatingDeclaration")["data"]
    want = dict(CFG["age_rating"])
    s, j = call("PATCH", f"/v1/ageRatingDeclarations/{ard['id']}", {"data": {"type": "ageRatingDeclarations", "id": ard["id"], "attributes": want}})
    if s != 200:  # fall back to one field at a time so one bad field doesn't block the rest
        for k, v in want.items():
            s1, _ = call("PATCH", f"/v1/ageRatingDeclarations/{ard['id']}", {"data": {"type": "ageRatingDeclarations", "id": ard["id"], "attributes": {k: v}}}, quiet=True)
            if s1 != 200 and v in (False, "NONE"):
                alt = "NONE" if v is False else False
                s1, _ = call("PATCH", f"/v1/ageRatingDeclarations/{ard['id']}", {"data": {"type": "ageRatingDeclarations", "id": ard["id"], "attributes": {k: alt}}})
            if s1 != 200: say(f"  age rating field {k} not set")
    left = [k for k, v in get(f"/v1/appInfos/{info['id']}/ageRatingDeclaration")["data"]["attributes"].items() if v is None]
    say("- age rating answered; still blank:", left)

    # 3. version: string, copyright, text
    vers = get(f"/v1/apps/{APP}/appStoreVersions?filter[appStoreState]=PREPARE_FOR_SUBMISSION,DEVELOPER_REJECTED,REJECTED,METADATA_REJECTED")["data"]
    if not vers: say("!! no editable version"); return
    v = vers[0]; vid = v["id"]
    s, _ = call("PATCH", f"/v1/appStoreVersions/{vid}", {"data": {"type": "appStoreVersions", "id": vid,
                "attributes": {"versionString": CFG["version"], "copyright": CFG["copyright"], "releaseType": "AFTER_APPROVAL"}}})
    say(f"- version {CFG['version']} + copyright:", s)
    import re as _re
    desc = open(os.path.join(ROOT, CFG["description_file"])).read().strip()
    desc = _re.sub(r"[\U00010000-\U0010FFFF\u2600-\u27BF\uFE0F]\s?", "", desc)  # App Store text can't hold emoji
    for l in get(f"/v1/appStoreVersions/{vid}/appStoreVersionLocalizations")["data"]:
        a = {"description": desc, "keywords": CFG["keywords"], "promotionalText": CFG["promo"], "supportUrl": CFG["support_url"], "marketingUrl": CFG.get("marketing_url")}
        s, _ = call("PATCH", f"/v1/appStoreVersionLocalizations/{l['id']}", {"data": {"type": "appStoreVersionLocalizations", "id": l["id"], "attributes": a}})
        say(f"- description ({len(desc)} chars), keywords, promo text, support url:", s)
        # screenshots
        sets = {st["attributes"]["screenshotDisplayType"]: st for st in get(f"/v1/appStoreVersionLocalizations/{l['id']}/appScreenshotSets?include=appScreenshots")["data"]}
        for dtype, files in CFG["screenshots"].items():
            st = sets.get(dtype)
            if st and len(st["relationships"]["appScreenshots"].get("data") or []) == len(files) and not os.environ.get("RESHOOT"):
                say(f"- screenshots {dtype}: already {len(files)}, kept"); continue
            if st:
                for sc in st["relationships"]["appScreenshots"].get("data") or []:
                    call("DELETE", f"/v1/appScreenshots/{sc['id']}")
                sid = st["id"]
            else:
                s, j = call("POST", "/v1/appScreenshotSets", {"data": {"type": "appScreenshotSets", "attributes": {"screenshotDisplayType": dtype},
                            "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": l["id"]}}}}})
                if s != 201: continue
                sid = j["data"]["id"]
            okn = sum(upload("/v1/appScreenshots", "appScreenshotSets", sid, "appScreenshotSet", f, "appScreenshots") for f in files)
            say(f"- screenshots {dtype}: {okn}/{len(files)} uploaded")

    # 4. attach build
    bl = get(f"/v1/builds?filter[app]={APP}&filter[preReleaseVersion.version]={CFG['version']}&filter[processingState]=VALID&sort=-uploadedDate&limit=1")
    if bl and bl["data"]:
        b = bl["data"][0]
        s, _ = call("PATCH", f"/v1/appStoreVersions/{vid}/relationships/build", {"data": {"type": "builds", "id": b["id"]}})
        say(f"- attached build {CFG['version']} ({b['attributes']['version']}):", s)
    else:
        say(f"- no processed build {CFG['version']} yet, build not attached")

    # 5. review details
    rd_attrs = dict(CFG["review"])
    rd = get(f"/v1/appStoreVersions/{vid}/appStoreReviewDetail")
    if rd and rd.get("data"):
        s, _ = call("PATCH", f"/v1/appStoreReviewDetails/{rd['data']['id']}", {"data": {"type": "appStoreReviewDetails", "id": rd["data"]["id"], "attributes": rd_attrs}})
    else:
        s, _ = call("POST", "/v1/appStoreReviewDetails", {"data": {"type": "appStoreReviewDetails", "attributes": rd_attrs,
                    "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": vid}}}}})
    say("- review contact + notes:", s)

    # 6. price (free) and countries
    allt = [t["id"] for t in get("/v1/territories?limit=200")["data"]]
    terrs = [t for t in allt if t not in CFG.get("exclude_territories", [])]
    if not (get(f"/v1/appPriceSchedules/{APP}/manualPrices") or {}).get("data"):
        pp = get(f"/v1/apps/{APP}/appPricePoints?filter[territory]=GBR&limit=200")
        free = next(p["id"] for p in pp["data"] if float(p["attributes"]["customerPrice"]) == 0)
        s, _ = call("POST", "/v1/appPriceSchedules", {"data": {"type": "appPriceSchedules", "relationships": {
                    "app": {"data": {"type": "apps", "id": APP}}, "baseTerritory": {"data": {"type": "territories", "id": "GBR"}},
                    "manualPrices": {"data": [{"type": "appPrices", "id": "${p1}"}]}}},
                    "included": [{"type": "appPrices", "id": "${p1}", "attributes": {"startDate": None},
                                  "relationships": {"appPricePoint": {"data": {"type": "appPricePoints", "id": free}}}}]})
        say("- price Free:", s)
    if not (get(f"/v1/apps/{APP}/appAvailabilityV2") or {}).get("data"):
        s, _ = call("POST", "/v2/appAvailabilities", {"data": {"type": "appAvailabilities", "attributes": {"availableInNewTerritories": True},
                    "relationships": {"app": {"data": {"type": "apps", "id": APP}},
                                      "territoryAvailabilities": {"data": [{"type": "territoryAvailabilities", "id": "${t%s}" % t} for t in allt]}}},
                    "included": [{"type": "territoryAvailabilities", "id": "${t%s}" % t, "attributes": {"available": t in terrs},
                                  "relationships": {"territory": {"data": {"type": "territories", "id": t}}}} for t in allt]})
        say(f"- countries: {len(terrs)} (all except {CFG.get('exclude_territories')}):", s)

    # 7. in-app purchases
    have = {p["attributes"]["productId"]: p for p in get(f"/v1/apps/{APP}/inAppPurchasesV2?limit=50")["data"]}
    for p in CFG["iaps"]:
        if p["id"] in have:
            iid = have[p["id"]]["id"]; say(f"- IAP {p['id']} exists ({have[p['id']]['attributes']['state']})")
        else:
            s, j = call("POST", "/v2/inAppPurchases", {"data": {"type": "inAppPurchases", "attributes": {"name": p["ref"], "productId": p["id"],
                        "inAppPurchaseType": p["type"], "familySharable": False, "reviewNote": p.get("note", "")},
                        "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})
            if s != 201: continue
            iid = j["data"]["id"]; say(f"- IAP {p['id']} created")
        if not (get(f"/v2/inAppPurchases/{iid}/inAppPurchaseLocalizations") or {}).get("data"):
            call("POST", "/v1/inAppPurchaseLocalizations", {"data": {"type": "inAppPurchaseLocalizations", "attributes": {"locale": "en-GB", "name": p["name"], "description": p["desc"]},
                 "relationships": {"inAppPurchaseV2": {"data": {"type": "inAppPurchases", "id": iid}}}}})
        if not (get(f"/v1/inAppPurchasePriceSchedules/{iid}/manualPrices") or {}).get("data"):
            pts, url = [], f"/v2/inAppPurchases/{iid}/pricePoints?filter[territory]=GBR&limit=200"
            while url:
                j = get(url); pts += j["data"]; url = j.get("links", {}).get("next")
            pt = next((x["id"] for x in pts if abs(float(x["attributes"]["customerPrice"]) - p["gbp"]) < 0.001), None)
            if not pt: say(f"  !! no GBP price point {p['gbp']}"); continue
            s, _ = call("POST", "/v1/inAppPurchasePriceSchedules", {"data": {"type": "inAppPurchasePriceSchedules", "relationships": {
                        "inAppPurchase": {"data": {"type": "inAppPurchases", "id": iid}}, "baseTerritory": {"data": {"type": "territories", "id": "GBR"}},
                        "manualPrices": {"data": [{"type": "inAppPurchasePrices", "id": "${ip}"}]}}},
                        "included": [{"type": "inAppPurchasePrices", "id": "${ip}", "attributes": {"startDate": None},
                                      "relationships": {"inAppPurchasePricePoint": {"data": {"type": "inAppPurchasePricePoints", "id": pt}}}}]})
            say(f"  price £{p['gbp']}:", s)
        if not get(f"/v2/inAppPurchases/{iid}/inAppPurchaseAvailability"):
            s, _ = call("POST", "/v1/inAppPurchaseAvailabilities", {"data": {"type": "inAppPurchaseAvailabilities", "attributes": {"availableInNewTerritories": True},
                        "relationships": {"inAppPurchase": {"data": {"type": "inAppPurchases", "id": iid}},
                                          "availableTerritories": {"data": [{"type": "territories", "id": t} for t in terrs]}}}})
            say("  availability:", s)
        shot = (get(f"/v2/inAppPurchases/{iid}/appStoreReviewScreenshot") or {}).get("data")
        shot_state = ((shot or {}).get("attributes", {}).get("assetDeliveryState") or {}).get("state")
        if shot and (os.environ.get("IAP_RESHOOT") or shot_state not in ("COMPLETE", "UPLOAD_COMPLETE") or (
                shot_state == "UPLOAD_COMPLETE" and p["id"] in have and have[p["id"]]["attributes"]["state"] == "MISSING_METADATA")):
            say("  review screenshot state", shot["attributes"].get("assetDeliveryState"), "-> replacing")
            call("DELETE", f"/v1/inAppPurchaseAppStoreReviewScreenshots/{shot['id']}"); shot = None
        locs = (get(f"/v2/inAppPurchases/{iid}/inAppPurchaseLocalizations") or {}).get("data") or []
        say("  check: localizations", [(l["attributes"]["name"], l["attributes"].get("state")) for l in locs],
            "prices", len((get(f"/v1/inAppPurchasePriceSchedules/{iid}/manualPrices") or {}).get("data") or []), "shot", shot and shot["attributes"].get("assetDeliveryState"), "availability", bool(get(f"/v2/inAppPurchases/{iid}/inAppPurchaseAvailability")))
        if not shot:
            ok = upload("/v1/inAppPurchaseAppStoreReviewScreenshots", "inAppPurchases", iid, "inAppPurchaseV2", CFG["iap_review_shot"], "inAppPurchaseAppStoreReviewScreenshots")
            say("  review screenshot:", ok)
    say("# END FILL (nothing was submitted)")
