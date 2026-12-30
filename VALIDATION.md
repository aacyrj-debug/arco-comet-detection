# Release-candidate verification — 30 December 2026

All results below are actual checks against the supplied historical research archive or the official public data source. New scientific claims: none.

| Check | Result |
|---|---|
| Historical archive checksum | 331/331 original per-file SHA-256 matches |
| Release offline regression | 6/6 tests passed; all original derived metrics exactly recalculated |
| Historical positive cmt1434 | 13 provided FITS replayed; 5 methods returned counts 8, 13, 13, 13, 1 |
| Fresh public-data positive replay | Cold-cache standalone runner succeeded with official AWS range downloads and per-FITS byte hashes; 5 methods |
| Historical positive prediction | Exact canonical SHA-256 b660e3d7cfa5d21b4c342b2e5202faa77a9a10c32930fd432394e53dd71d1fdf |
| Historical unannotated control 45007685 | 10 FITS fetched from official public AWS data with historic tail index, block and per-FITS hashes verified; 5 methods returned counts 0, 1, 0, 0, 0 |
| Historical control prediction | Exact canonical SHA-256 bcbc97c2af92adab09d89a1f138194328e69df0325ea917e938c42498e4271a0 |

Python 3.12.16; NumPy 2.3.5; SciPy 1.17.0; Astropy 7.2.0; Pillow 13.0.0. The control used the original cached index in the supplied archive plus an independently downloaded public byte range; only the positive replay is packaged as a standalone command. These two cases are verification of reproducibility, not an independent performance study. The control's true negative status remains unknown.

Limits: no rerun of all 95 series, no independent adjudication, no source authorship/license attestation beyond available archive provenance, no claim that the discovery gate passed. Original archive and raw/cached science data excluded from release ZIP. No public release was made.
