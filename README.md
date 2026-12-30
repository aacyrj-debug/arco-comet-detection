# ARCO II — Coronagraph comet candidate detection

Exploratory, reproducible image-processing research on existing SOHO/LASCO C2 observations. This repository candidate contains an immutable core of the original 26 December 2026 analysis, an example runner and a check of the archived aggregate metrics. It is not a validated discovery pipeline.

## Historical result

On a frozen reserve containing 1,212 FITS across 95 series, ARCO II recovered 30/36 A/B references (83.3%; two-sided 95% Wilson interval 68.1%–92.1%), versus 26/36 for the frozen ARCO I variant. The prespecified lower-bound gate was 70%; it failed. The full method recovered 42/65 labelled positive series. Geometric coverage improved from 554/906 (61.1%) to 878/906 (96.9%). This is data coverage, not detection probability. Among 29 processed unannotated controls, three unmatched segments were retained; zero controls received independent adjudication, so genuine false-positive rate and precision could not be estimated. Two excluded-by-geometry failures remain counted where appropriate; none were retrospectively removed to improve the result.

**No new comet was claimed or sought after the failed gate.** A future validation requires a separately frozen reserve, independent control adjudication, and calibration/artifact checks. The historic protocol and decision are in `docs/`.

## Quick start

Python 3.12; the historical dependency versions are recorded in `requirements.txt`. Use a virtual environment and install the published dependencies:

    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v

This offline test recalculates historical aggregate results from derived CSV outputs (no FITS). It does not reproduce the raw detector run.

To reproduce the original positive example from official public AWS bytes (about 16.5 MB on a cold cache):

    python reproduce_example.py example-run

Choose a new directory. The runner downloads only the historical public byte ranges, validates block and per-FITS hashes, executes the frozen detector/engine through the original bench, and compares the canonical prediction SHA-256. The original archive's exact output is used as the reference fingerprint; no images, raw bytes, per-frame ground-truth coordinates, credentials or local-machine history are bundled. A different environment may produce numerical differences; treat any digest failure as a reproducibility failure, not a discovery.

`archive.py`, `bench.py`, `detector.py`, `engine.py`, `score.py`, and `stats.py` are unchanged original artifacts. The standalone example wrapper and tests are new packaging aids. Full original collection/replay and scoring scripts rely on the larger research archive; those are not presented as runnable from this reduced release.

## Data and acknowledgment

Public source: [NASA SOHO/LASCO2 comet challenge on AWS](https://registry.opendata.aws/nasa-soho-comet-challenge-on-aws/), accessed 26 December 2026 for the experiment. The registry states unrestricted use of the data. The [SOHO copyright notice](https://soho.nascom.nasa.gov/data/summary/copyright2.html) and [publications acknowledgment](https://soho.nascom.nasa.gov/publications/acknowledgment.html) apply. Courtesy of SOHO/LASCO consortium. SOHO is a project of international cooperation between ESA and NASA.

The historical code archive did not carry an explicit software license. The project owner has now authorized MIT for the original project-owned code listed in LICENSE-SCOPE.md; this license does not extend to source images, external data or dependencies. Raw SOHO data and third-party software are not redistributed. See `PROVENANCE.md`.
