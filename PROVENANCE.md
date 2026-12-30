# Provenance and scope

- Source research package: ARCO-II.zip. SHA-256: 0a1e9fbfb6d08529d07875a6b3b5827e76d72c45c51cc9f023bd67a6ff6caa50.
- All 331 historical package SHA-256 entries verified against the source archive; none differed.
- Preserved source files and their hashes are listed in `ORIGINAL-SHA256.txt`; historical data and derived cases are separated. The only example manifest is the original 13-row public FITS identifier/hash/header selection. The case expectation contains historic counts and prediction fingerprints, not pixels or reference coordinates. Historical aggregate CSV and JSON files are computed outputs, not raw images.
- Python packages are external pinned dependencies only, not copied source. The source ZIP had no standalone code license; the project owner has authorized MIT for project-owned software in this release. No third-party code was intentionally vendored.
- Dataset terms verified against https://registry.opendata.aws/nasa-soho-comet-challenge-on-aws/ and https://soho.nascom.nasa.gov/data/summary/copyright2.html. Attribution is preserved in the README.
- The control example is an unannotated group with no final candidate in stored outputs, not a known-negative ground truth. In the public candidate, images and predictions for the control are absent; only the derived count/hash are retained.
