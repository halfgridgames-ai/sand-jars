# BETA LOG
- beta test info: 200
- beta review contact: 200
- build 1.1.0 30
- before: {"autoNotifyEnabled": true, "internalBuildState": "READY_FOR_BETA_TESTING", "externalBuildState": "READY_FOR_BETA_SUBMISSION"}
  !! POST /v1/betaAppReviewSubmissions -> 422 There was an error processing your request.: Please try again later.
- sent to TestFlight beta review: 422
- PUBLIC LINK: https://testflight.apple.com/join/55X4FGcm enabled True
- after: {"autoNotifyEnabled": true, "internalBuildState": "READY_FOR_BETA_TESTING", "externalBuildState": "READY_FOR_BETA_SUBMISSION"}
# END BETA (App Store review untouched)
# App Store Connect report: Sand Jars (6841436080)  mode=beta  2026-12-13 20:57 UTC
## App
{
 "accessibilityUrl": null,
 "name": "Sand Jars: Sand Sort Puzzle",
 "bundleId": "com.halfgridgames.sandjars",
 "sku": "sandjars",
 "primaryLocale": "en-GB",
 "isOrEverWasMadeForKids": false,
 "subscriptionStatusUrl": null,
 "subscriptionStatusUrlVersion": null,
 "subscriptionStatusUrlForSandbox": null,
 "subscriptionStatusUrlVersionForSandbox": null,
 "contentRightsDeclaration": "DOES_NOT_USE_THIRD_PARTY_CONTENT",
 "streamlinedPurchasingEnabled": true,
 "groupPurchaseInvitationMode": "APPLE_HOSTED"
}
## App infos
{
 "id": "e70f734d-f6fd-4f57-bb00-044ddea6ae55",
 "appStoreState": "PREPARE_FOR_SUBMISSION",
 "state": "PREPARE_FOR_SUBMISSION",
 "appStoreAgeRating": "FOUR_PLUS",
 "australiaAgeRating": null,
 "brazilAgeRating": "L",
 "brazilAgeRatingV2": "SELF_RATED_L",
 "franceAgeRating": null,
 "koreaAgeRating": "ALL",
 "rels": {
  "primaryCategory": "GAMES",
  "primarySubcategoryOne": "GAMES_PUZZLE",
  "primarySubcategoryTwo": null,
  "secondaryCategory": null,
  "secondarySubcategoryOne": null,
  "secondarySubcategoryTwo": null
 }
}
  infoLoc 72398485-6197-498b-96c5-dac2bf16482c {"locale": "en-GB", "name": "Sand Jars: Sand Sort Puzzle", "subtitle": "Pour, sort and relax", "privacyPolicyUrl": "https://halfgridgames-ai.github.io/privacy.html", "privacyChoicesUrl": null, "privacyPolicyText": null}
  ageRating e70f734d-f6fd-4f57-bb00-044ddea6ae55 {"advertising": true, "alcoholTobaccoOrDrugUseOrReferences": "NONE", "contests": "NONE", "datingAndRelationships": false, "gambling": false, "gamblingSimulated": "NONE", "gunsOrOtherWeapons": "NONE", "healthOrWellnessTopics": false, "kidsAgeBand": null, "lootBox": false, "medicalOrTreatmentInformation": "NONE", "messagingAndChat": false, "parentalControls": false, "profanityOrCrudeHumor": "NONE", "ageAssurance": false, "sexualContentGraphicAndNudity": "NONE", "sexualContentOrNudity": "NONE", "sharedLocation": false, "socialMedia": false, "socialMediaAgeRestricted": false, "horrorOrFearThemes": "NONE", "matureOrSuggestiveThemes": "NONE", "unrestrictedWebAccess": false, "userGeneratedContent": false, "violenceCartoonOrFantasy": "NONE", "violenceRealisticProlongedGraphicOrSadistic": "NONE", "violenceRealistic": "NONE", "ageRatingOverride": "NONE", "ageRatingOverrideV2": "NONE", "koreaAgeRatingOverride": "NONE", "gracRatingClassificationNumber": null, "developerAgeRatingInfoUrl": null}
## Versions
{"id": "650b4ceb-b048-4946-a137-49f907582613", "platform": "IOS", "versionString": "1.1.0", "appStoreState": "PREPARE_FOR_SUBMISSION", "appVersionState": "PREPARE_FOR_SUBMISSION", "copyright": "2026 Half Grid Games", "reviewType": "APP_STORE", "releaseType": "AFTER_APPROVAL", "earliestReleaseDate": null, "usesIdfa": null, "downloadable": true, "createdDate": "2026-12-01T03:22:30-08:00"}
  build: {"id": "1443dd17-8e87-4488-a2c5-f1e74e70407f", "version": "26", "processingState": "VALID", "uploadedDate": "2026-12-13T05:26:53-08:00"}
  versionLoc 4b82e4eb-8819-41f2-8def-3eee1d92382f {"description": "Pour, sort, relax. Sand Jars is a calm colour-sorting puzzle with real falling s", "locale": "en-GB", "keywords": "sand,sort,colour,color,water,ball,jar,bottle,relaxing,asmr,satisfying,calm,brain,logic,pour,art", "marketingUrl": null, "promotionalText": "Pour real falling sand, sort every colour and turn each level into a layer of sand art. A calm puzzle with a new Daily Jar every day.", "supportUrl": "https://halfgridgames-ai.github.io/", "whatsNew": null}
    shots APP_IPHONE_67 5
    shots APP_IPAD_PRO_3GEN_129 5
  reviewDetail: {"id": "d2753b92-6141-4660-8e9c-d0807691952d", "contactFirstName": "Joseph", "contactLastName": "Burgess", "contactPhone": "+447404611085", "contactEmail": "halfgridgames@gmail.com", "demoAccountName": null, "demoAccountPassword": null, "demoAccountRequired": false, "notes": "Sand Jars is a free, offline sand colour-sorting puzzle for all ages. No account or login is needed.\n\nHow to play: tap a jar to pick it up, then tap another jar to pour the top layer of sand into it (only onto the same colour or an empty jar). Sort every colour into its own jar to win. Level 1 shows a short tutorial.\n\nExternal services: Google AdMob for ads (max content rating PG; interstitials only between levels from level 15, at least 3 minutes apart; optional rewarded videos), the Google UMP consent form and Apple's App Tracking Transparency prompt shown after the first finished level, and Apple in-app purchases (Shop on the home screen; Restore purchases is in the shop). No account or login. Progress is stored only on the device. No regional differences. All art and sounds were made for this game."}
## Builds
{"id": "266b415a-c476-4876-a024-e597ae073052", "short": "1.1.0", "version": "30", "processingState": "VALID", "uploadedDate": "2026-12-13T05:41:04-08:00", "expired": false, "usesNonExemptEncryption": false}
{"id": "1443dd17-8e87-4488-a2c5-f1e74e70407f", "short": "1.1.0", "version": "26", "processingState": "VALID", "uploadedDate": "2026-12-13T05:26:53-08:00", "expired": false, "usesNonExemptEncryption": false}
{"id": "3caab1f4-6296-4f8d-b038-4e24f353b0fa", "short": "1.1.0", "version": "23", "processingState": "VALID", "uploadedDate": "2026-12-01T03:42:09-08:00", "expired": true, "usesNonExemptEncryption": false}
## Pricing / availability
priceSchedule: {"base": "GBR", "manual": 1}
availability: {"id": "6841436080", "availableInNewTerritories": true}
  territories available: 174 of 175
## In-app purchases
{"id": "6846734291", "productId": "sj_coins_14000", "name": "14,000 coins", "inAppPurchaseType": "CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846734335", "productId": "sj_coins_2500", "name": "2,500 coins", "inAppPurchaseType": "CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846734509", "productId": "sj_coins_40000", "name": "40,000 coins", "inAppPurchaseType": "CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846734252", "productId": "sj_coins_6000", "name": "6,000 coins", "inAppPurchaseType": "CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846734332", "productId": "sj_coins_600", "name": "600 coins", "inAppPurchaseType": "CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846734545", "productId": "sj_big_sand_saver", "name": "Big Sand Saver", "inAppPurchaseType": "CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846734446", "productId": "sj_jar_pack", "name": "Jar pack", "inAppPurchaseType": "NON_CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846734122", "productId": "sj_no_ads_bundle", "name": "No-Ads Bundle", "inAppPurchaseType": "NON_CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846734235", "productId": "sj_remove_ads", "name": "Remove ads", "inAppPurchaseType": "NON_CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846734393", "productId": "sj_sand_saver", "name": "Sand Saver", "inAppPurchaseType": "CONSUMABLE", "state": "READY_TO_SUBMIT"}
{"id": "6846733012", "productId": "sj_starter_pack", "name": "Starter Pack", "inAppPurchaseType": "NON_CONSUMABLE", "state": "READY_TO_SUBMIT"}
## TestFlight groups
{"id": "b641b2e9-0680-49d6-9865-00278d6ebe0e", "name": "Public link", "isInternalGroup": false, "publicLinkEnabled": true, "publicLink": "https://testflight.apple.com/join/55X4FGcm", "publicLinkLimit": 10}
  builds: ['30', '26']
  betaDetail 266b415a-c476-4876-a024-e597ae073052 {"autoNotifyEnabled": true, "internalBuildState": "READY_FOR_BETA_TESTING", "externalBuildState": "READY_FOR_BETA_SUBMISSION"}
  betaDetail 1443dd17-8e87-4488-a2c5-f1e74e70407f {"autoNotifyEnabled": true, "internalBuildState": "READY_FOR_BETA_TESTING", "externalBuildState": "READY_FOR_BETA_SUBMISSION"}
  betaDetail 3caab1f4-6296-4f8d-b038-4e24f353b0fa {"autoNotifyEnabled": true, "internalBuildState": "EXPIRED", "externalBuildState": "EXPIRED"}
## Review submissions
