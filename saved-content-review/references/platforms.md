# Platform coverage and cleanup evidence

Verify the intended live account and selected collection/folders before any scan or cleanup. Account IDs and allowed folders are local configuration, not examples to copy from this package. Prefer configured query/refresh interfaces, using BrowserOS neo for required authenticated page interaction.

## Xiaohongshu

Use the existing login in BrowserOS neo. Confirm the intended profile and active Favorites tab before collection. Follow the shared browser rules and `browseros-neo` for browser selection and task-tab cleanup.

Enumerate virtualized cards and available pages. Deduplicate stable note IDs and record the displayed total, accessible unique count, pagination endpoint, and inaccessible records separately. The endpoint does not explain a count gap. Keep canonical note URLs in the inventory and any required access parameters in scoped execution evidence.

Read each accessible note's text and relevant images or video. Use observed subtitles and metadata for that note where available. Report per-item coverage and access gaps. Keep cookies and unrelated page state out of the export.

Save the inventory with source links, summaries, and reading coverage. Apply the separate cleanup criteria below only when authorized, retain before-and-after evidence, and close task-created tabs after saving.

## Douyin

Verify the selected favorites/video view and wait for actual records or a positive empty-state message. Collections, music, likes and other tabs are separate scopes. Preserve stable content IDs and access limitations; loading or blocked pages do not prove emptiness.

If a public media lookup exposes no media while the exact post plays in the authorized Neo session, do not label the account expired. When the installed downloader documents a content-only page-data input, pass only that post's stable ID and rendered media fields through that supported input. Verify the page URL, loaded player and source identity first; retain the original lookup error and acquisition/readback receipts. Do not export authentication, unrelated page state or invent a private API fallback. If the supported bridge is unavailable, retain the item with the exact access gap.

## Bilibili

Verify the current account and exact owned folder memberships. Process only the selected folders. Removing one membership is not global unfavoriting; preserve unrelated memberships. An authenticated CLI and rendered page can be independent evidence when both are available.

## TikTok Favorites

Use the owner profile's `tiktok.json` for the authorized account and first collection day. Confirm the signed-in Profile handle and selected Favorites → Posts tab in Neo. Keep Collections, Liked and uploads out of scope. Record the displayed Posts total, stable numeric IDs and canonical creator post URLs. Compare unique cards to the displayed total and retain a count gap if pagination ends or access fails early. An empty collection needs explicit no-posts evidence.

Open a post from Favorites when direct navigation fails. Confirm that the open player or photo carousel belongs to the selected ID before reading. For video, inspect duration, audio and visual carriers. Fetch only caption URLs exposed for the exact post and check the whole track against the video's timeline and relevant visuals. Use the existing reading and recognition rules for gaps. For media archival, use the configured full-original route and verify every item. If only the browser player is available and the installed tools cannot obtain the exact source media, retain it with the precise gap.

TikTok is archive-only. Deduplicate by `tiktok:<post-id>` and canonical URL against the ledger and Reading Inbox. After independent archive and index verification, record `archived` with `save_outcome:verified` and the archive readback path. Treat verified TikTok archives as reconciliation on later runs, even if they are still favorited. Re-enumerate and report retained archives separately from work pending. Do not use the favorite toggle, change collection membership, or record TikTok as a removal.

## Cleanup

Normal cleanup requires authorization plus verified archival, adequate source/media coverage, canonical saved/index identity and readback. A single source may have several memberships; record precisely what was removed.

Platform-confirmed invalid favorites can use a separately authorized invalid-record route. A record needs identifiable current evidence of invalidity; anonymous count gaps, access errors, missing subtitles and login failures do not qualify. Keep invalid removals separate from successfully archived sources. Do not guess IDs to satisfy a displayed count.

Preserve pre-action evidence and verify the source state after action. If the result is uncertain, reconcile before retrying. Never treat a workflow description, historical receipt or this package's installation as cleanup authorization.

For toggle-based cleanup, finish one source's acceptance before toggling the next: record its exact intent, click once, wait for the rendered state to settle, then independently reload the loaded source and scoped collection. A successful click call and an immediate unchanged icon prove neither removal nor rejection. Require the exact membership to be absent before recording success. If the outcome remains unknown, retain the pending intent and reconcile it; only a fresh read proving the first action was not applied permits a new bounded intent. A page whose account or content is still loading cannot provide that proof.
