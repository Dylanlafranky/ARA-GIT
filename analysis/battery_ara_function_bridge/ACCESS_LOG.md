# T476 source access log — 9 September 2026

**Status: archive not acquired; empirical test unrun.** No source-access outcome is an ARA result. This records completed attempts without scheduling further retries.

| Route | Observed outcome |
|---|---|
| Existing local pulse archive and schema | Available from the preceding battery study; new full-discharge archive absent |
| Public file download through Python | Initial local network restriction; approved network attempt then timed out without archive bytes |
| Official archive GET through curl | Repeated zero-byte timeouts; a longer attempt returned HTTP 502 |
| Official alternate RADAR service hostname | HTTP 502, zero archive bytes |
| Frontend public download-link resolver | HTTP 200; supplied the same official download URL, not the archive |
| Public whole-archive content route, small range request | Timeout, zero bytes |
| Browser Content → cell_eocv2.zip → Download | Reached the data-user terms; Dylan approved acceptance after reviewing the explanation |
| Browser Accept | Click completed; subsequent page read reported target closed, reconnection timed out; no completed download found |
| Final approved direct GET | curl timeout after 50 seconds, HTTP 000, zero bytes |

The browser and direct download routes both failed to produce a file. This demonstrates an access failure from this environment; it does not establish whether the repository is unavailable to every user. Local checks found no completed archive in the experiment source folder, user Downloads or recent browser-download artifact directories.

Expected file is `cell_eocv2.zip`, 93,167,507 bytes, publisher MD5 `b4f42914c8eaf176fd47e33e6f112d7c`. Verify the public metadata hash before extraction. No account, purchase or ARA upload was involved. No automatic approval-review rejection blocked the download.

## Resume boundary

The next required input is this exact published archive. Keep the six development cells and three reserved transfer cells fixed. Do not replace independently measured full-discharge energy with pulse-derived energy or estimated state of health. Retrieve/verify the archive, inspect development source quality, then execute the preserved transfer procedure. Any required code correction must be recorded with its reason and a new versioned freeze before transfer access.
