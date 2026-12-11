Historical record for version 0.1. See [the current audit](../FINAL_AUDIT_REPORT.md).

# Verification • 11 December 2026

Windows 11 x64 build 26200, Python 3.12.16, Qt 6.12.1. Synthetic or timer-only fixtures only. No actual monitoring performed. See Acceptance.md for all 45 checks.

## Automated runs

The final source run passed all 14 tests in 30.361 s. Tests drive offscreen widgets, check state changes and compare returned values. The raw run is in tests.log.

| Test | Expected behavior | Observed |
|---|---|---|
| aggregate | Two presses, half backspace share, five pixels and one click and switch | Matched |
| backup | Restore settings and refuse demo backup | Matched |
| baseline_reset | Match independent median and advance cutoff | Matched |
| cohort | Three cluster counts total 120 and two study fixtures each evaluated | Matched |
| consent_focus | Reject missing consent, accept timer only, pause at interval and discard | Matched |
| import | Reject duplicate IDs, demo marker, NaN and invalid rating | Matched |
| lifecycle | Persist 65 active seconds, missing inputs and rating 4 | Matched |
| no_leakage | Extreme last row absent in training, repeated metrics agree, incompatible version refused | Matched |
| readiness | Reject missing labels or just one class | Matched |
| recovery | Reopen live checkpoint as excluded | Matched |
| research | Six models, 96 early rows, 24 predictions, explanation, CSV, PDF and profile isolation | Matched |
| routes | No horizontal scroll on 20 routes for demo and empty profile at 1366×768 and 1920×1080 | Matched |
| settings_and_rules | Theme and route persist, snooze changes, delete temporary profile | Matched |
| tasks | Create and mark complete | Matched |

The first offscreen screenshots had missing fonts. Test setup now points Qt to the local Windows font directory. Overview, Welcome and Results were visually reviewed. The suite exposed a closed-database timer callback and a default break-length type error. Both were repaired before the final run. Ruff syntax, import and undefined-name checks passed. Mypy checked the three application modules using mypy.ini with untyped third-party packages excluded from dependency analysis. This is not strict type coverage.

## Artifacts

All 15 notebook code examples ran as Python in the project environment. No Jupyter frontend was tested. Four study PDFs and the demo PDF were rendered with PDFium and reviewed as a contact sheet. The presentation is HTML with local images. No PowerPoint export was attempted.

## Deployment tests

Setup and Portable use the same bundled Qt application. The smoke option creates a disposable profile location, opens the window offscreen, loads 120 demo rows, runs clustering and anomaly detection, trains six models, explains an estimate, creates a PDF and closes. A long sandbox path caused an initial failure. The launcher now uses a short extraction path and passes it to the child. See release.log for both final return codes. Earlier package.log records the historical timeout. The smoke option bypasses shortcut creation, installation and registry edits.

## Remaining validation

No clean-machine installation, physical sensor validation, display scaling matrix, accessibility audit, sustained CPU or battery benchmark, corrupted-backup fuzzing or genuine participant study. UI assertions cover selected actions. Review KNOWN_LIMITATIONS.md before a pilot.
