# NeuroAdapt AI • Final audit report

11 December 2026 | Windows 11 x64 build 26200 | Python 3.12.16 | Qt 6.12.1 | PyInstaller 6.22.3

**Decision — suitable for a supervised synthetic demonstration.** Human research readiness remains unverified. No actual personal profile, participant data or live input was used. All personal-mode test records were disposable fixtures. No shortcuts, installation registry entries or external publication were requested by the tests.

## Builds audited

| File | Bytes | Final SHA-256 |
|---|---:|---|
| E:\reserch project\NeuroAdapt-AI\Windows-Application\NeuroAdapt-AI-Portable.exe | 152541696 | 48CC3D86180F32067CA5505AEC7C10E03E10D907977E3FE36B56309B130F09F9 |
| E:\reserch project\NeuroAdapt-AI\Windows-Application\NeuroAdapt-AI-Setup.exe | 152543232 | 18F22E2FD9B8FF8C3DB731FB3D8628A1E9E4DB721E7A003999C8E027513F2A30 |

Both launchers are unsigned, assembly version 0.2.0.0. The actual staged executable is E:\reserch project\NeuroAdapt-AI\build\audit-dist\NeuroAdapt\NeuroAdapt.exe and requires its adjacent runtime. Use the two Windows-Application files for distribution testing. Older dist and dist2 trees are development artifacts. Earlier Test-Reports/Verification.md and Acceptance.md document the previous build.

The original Portable digest began F2872BCF and Setup began 18FCE63C. I independently launched the original Portable with --smoke and inspected the launcher's source. The original smoke check did not install the product and covered only a subset of the app. I rebuilt from the local source and checked the new archive against both final executables.

## Evidence and reproduction

- [Original run](Test-Reports/Audit/before.log) passed 14 tests in 37.463 seconds. No prior completion summary was used as test evidence.
- [Final discovery run](Test-Reports/tests.log) passed 22 tests in 67.090 seconds, including eight additional integration checks. Run RUN_TESTS.bat from this development checkout. Both suites use Qt offscreen, temporary directories and synthetic state. They stub native file pickers, confirmations and inputs. A button click in these tests verifies its connected behavior, not keyboard focus, native dialog appearance or every invalid input.
- [Packaged checks](Test-Reports/Audit/binaries.log) compared Python instruction bytes, names and nested constants for app, core and lab with the current source. All matched. CRC checks passed for 804 ZIP entries. Both EXEs contained the verified archive. Portable returned 0 in 36.89 seconds and Setup returned 0 in 29.27 seconds. These are full smoke durations including model fitting, not startup benchmarks. Both stderr streams were empty. The redirected local-data folders stayed empty and the temporary extraction directories disappeared.
- The revised packaged --smoke branch creates isolated storage, renders offscreen, explores synthetic patterns, fits six classifiers, explains a held-out observation, writes a PDF, visits every route and starts a sensor-free session. It checks persisted missing values and database integrity after close. It bypasses installation, desktop shortcut creation, registry changes and actual uninstallation.
- [Build log](Test-Reports/Audit/build.log) contains warnings for optional xgboost.testing without pytest, sklearn.utils._heap and scipy.special._cdflib. The tested classifiers and clustering ran inside the final bundle. [pip check](Test-Reports/Audit/pip.log) found no dependency conflicts. [Ruff](Test-Reports/Audit/lint.log) checked F, E9 and I. [Mypy](Test-Reports/Audit/types.log) checked the three runtime modules under mypy.ini, which skips imported code and permits missing third-party annotations.
- [Notebook run](Test-Reports/Audit/notebooks.log) executed the code cells of all 15 existing notebooks in separate namespaces. The notebook browser itself was not tested. Four study PDFs and the four-page [synthetic report](Test-Reports/Demo.pdf) were rendered and checked. The report test also checks the synthetic marker on each page.

## Findings and corrections

| Priority | Evidence in original implementation | Correction and verification |
|---|---|---|
| High | Backup restore copied sensor choices from a different profile. Start accepted any nonempty flags. | Stage restore in memory, reset flags and exclusions, record all-off state and reopen Privacy. Validate bit format and consent record before sensor activation. Restore, forged flags, unexpected views and same-file backups have regression coverage. |
| High | A timer-only session still polled foreground state and could query process names. | Timer-only bypasses Windows input APIs. Tests replace the Windows library with None for the timer path. Mocked disabled modalities, exclusion handling and sampling gaps have separate assertions. |
| High | The cohort test treated the same records in reverse order as another participant. Whole-file equality missed partial overlaps. | Reject repeated eligible session fingerprints across participants and repeated rows within imports. Reversed duplication now fails. Separate fixtures exercise the four estimators. Check repeated headers and known demo vectors even if their source marker changes. |
| High | Rating a new session cleared all stored models. Training could leave a partial comparison on write failure. | Preserve prior runs for first ratings on new sessions. Invalidate on historical label, inclusion or deletion changes. Save a comparison in one transaction. Regression checks distinguish new and corrected ratings. |
| High | Editing a task called Delete or Toggle entered the command branch. | Keep operation and title separate. Regression test creates, renames, completes, reopens and deletes both names. |
| Medium | An outer scaler saw all early rows before internal calibration folds. The future holdout was separate. | Calibration now contains a scaler per fold with no redundant outer transform. The independent outer evaluation still uses the final fifth. |
| Medium | Dataset fingerprints omitted column identity. XGBoost refits tracked only scikit-learn. | Include ordered feature indices and record/check XGBoost version. Legacy recipes lacking this metadata require retraining for explanation. |
| Medium | An immediate crash could leave an empty vector. Recovered rows prompted on every reopen. | Normalize incomplete live checkpoints to five missing values, exclude them and notify only on recovery. A fixture process exits abruptly with code 9 before the first full checkpoint. Reopening twice validates persistence and the one-time prompt. |
| Medium | Invalid seeds and malformed exclusions could reach processing. Focus settings changed during an existing interval. | Validate seeds and executable names, label controls and snapshot focus settings at session start. Form and timer tests exercise valid and invalid inputs. |
| Medium | At 1024×650 an Insights heading could shrink to 16 pixels despite a 38-pixel font metric. The original horizontal-scroll test passed. | Measure the layout after Qt has displayed the children and allow vertical scrolling. New tests check label heights, scroll range and horizontal overflow. See the contact sheets below. |
| Medium | Setup could overwrite existing same-name shortcuts and uninstall removed them without checking their targets. Clean source builds lacked an output folder. | Added shortcut existence and target checks, an uninstaller-file guard and build-directory creation. Compiled these changes. Actual shell integration still requires isolated installation testing. |
| Medium | Model bars rounded scores to tenths. The label could imply unrelated runs were a single comparison. | Display three decimal places, group by run and dataset, distinguish retrospective estimates and block incomplete or excluded latest sessions. |
| Low | Source references used stale line numbers. The test script skipped new suites and could lose the exit status. | Use function names, document CSV limitations, restore and calibration. Discover both suites and propagate the test result. The research table helper distinguishes personal and pooled counts and avoids overwriting an existing report. |

## Route and control review

I inspected the Qt wiring and exercised every route in demo and empty-profile states at 1366×768 and 1920×1080. The additional layout pass used 1024×650 and light, dark and system settings. [Light views](Test-Reports/Audit/views-0.png) and [dark views](Test-Reports/Audit/views-1.png) show all 20 demo routes. [Model comparison](Screenshots/Results.png) shows a trained state. The table distinguishes shared functionality from dedicated workflows.

| Route | Scope checked |
|---|---|
| Overview | Profile entry, demo banner, recent-duration bars, rating counts, Tasks, Reports and Focus links. The seven bars represent sessions, not calendar days. |
| Live Session | Start, pause, resume, notes, end and voluntary rating through shared controls. Pause from the global header. Timer-only and mocked transitions. |
| Sessions | Search, selection, details, feedback, correction/removal, inclusion, delete and selected export through the shared history table. |
| Focus | Start in Focus, interval pause, cancel, navigation toggle and settings link. Regular sessions do not automatically become focus sessions. |
| Insights | Stored rating distribution, rolling summaries, title visibility and vertical scrolling. |
| Tasks | Add, edit, complete, reopen, delete and command-like user text. |
| Activity Trends | Last seven stored sessions, duration units and relative scale. No continuous activity timeline. |
| Workload | Five self-rating bins. No generated workload percentages. |
| Personal Baseline | Independent median readback, task groups, missing values, three-sample rule, 30-row limit and reset. |
| Recommendations | Snooze, disable, enable and code inspection of time/task rules. No learned recommendation policy. |
| Research Lab | Clustering, unusual-pattern analysis and consenting-file comparison with two temporary fixture exports. |
| Dataset Manager | Personal import into empty storage, filters, duplicate rejection, selection, edits, JSON and CSV. |
| Model Training | Feature controls, invalid seed, cancellation, progress messages, six-method run and result link. |
| Model Comparison | Saved versions, selection, active preference, matrix, importance, scores, chart and JSON metrics export. |
| Experiments | Shared training and analysis controls, run history and exploratory export. No managed participant registry. |
| Explainability | Selected-model refit and local median substitution. Global permutation importance is descriptive. |
| Reports | All-session CSV, JSON and PDF, synthetic labeling, content and pagination. |
| Privacy | Consent refusal, executable exclusion input, all-off path, active-session discard and stop/save. |
| Settings | Dark mode, simplified workspace, interval validation, backup, restore, profile deletion and demo reset. |
| Help and Learning | Offline text and workflow review. No external API dependency. |

The controls remain visually utilitarian. Some research pages share a form, and long tables require scrolling. The tests cover distinct action paths, not a permutation of every button, profile state, keyboard shortcut and DPI setting. No independent accessibility certification is implied.

## Model and research integrity

I found no random production predictor, hardcoded performance result, fake progress percentage, remote inference service or placeholder model. Model choices, seed, label boundaries, coverage gates, cluster count and the 0.60 warning are explicit design constants. The warning has no empirical reliability guarantee. The seeded generator intentionally correlates features and ratings. A separate SQLite file holds the demonstration.

For each method I refitted the persisted recipe and recomputed macro F1, balanced accuracy and log loss from the final 24 demo rows using scikit-learn. They matched the stored reports. This is a separate calculation using the same metrics library, not an independent implementation of each statistic.

| Synthetic method | Train | Test | Macro F1 |
|---|---:|---:|---:|
| Majority | 96 | 24 | 0.15054 |
| Logistic | 96 | 24 | 0.57021 |
| Decision tree | 96 | 24 | 0.54976 |
| Forest | 96 | 24 | 0.65514 |
| Calibrated logistic | 96 | 24 | 0.45752 |
| XGBoost | 96 | 24 | 0.52222 |

**No participant outcomes can be inferred.** The individual model uses eligible rows in creation order. The cohort procedure trains A and B on other participants' prefixes. B also uses the target's early median. C and D use the target's own prefix. The study compares the same later observations within each person. The eligibility check examines class coverage in the holdout, so the evaluated population is selected. Repeated selection by test score, overlapping people under different aliases, manipulated timestamps, missingness, task imbalance and hardware drift remain threats. There is no prospective replication or validated clinical scale.

## Storage, privacy and process boundaries

The temporary databases showed schema version 1 and five application tables — settings, sessions, tasks, runs and audit. SQLite also maintained sqlite_sequence. No HTTP endpoints or separate server/service exist. The desktop timer and training worker communicate through the UI event loop and a queue. Worker cancellation is cooperative. A model currently fitting can finish before cancellation is applied. Refitting explanations is synchronous.

The collector retains the current held-key set and pointer position in process memory between polls. It persists numeric summaries, notes, labels and session context. Exclusion configuration stores process names. No actual keystroke or pointer collection was authorized or performed. Temporary profiles, mock Windows calls and database readback cannot establish actual sensor accuracy or OS-level privacy under all conditions. There is no password-field detector. Pause before sensitive activity. The app cannot prove that imported records are authentic or represent distinct consenting people.

In the final suite, four 20-route cycles ended with 24 Qt widgets each. Explicit test-window disposal removed unrelated retained test fixtures. The portable parent waits for its child and removes the extraction folder on a normal exit. No persistent service was found. The short check does not exclude native heap growth, orphan processes after a forced kill, residual extraction files after a crash or high CPU under sustained monitoring.

## Remaining gates

1. Run a visible installation and uninstall on a clean Windows account. Verify shortcuts, startup, replacement, failure recovery and Windows 10 separately. These unsigned packages have only been exercised through their isolated smoke mode here.
2. With informed permission, compare the five observed measures against known physical actions. Include fast typing, exclusions, lock/unlock, sleep, mixed DPI and multiple displays. No test here captured live input.
3. Keep raw profiles, exports and training snapshots private. There is no encryption, identity verification or tamper-proof provenance. Restore only trusted files. Backup validation checks structure and common invalid objects, not every malicious value.
4. Large-history performance, long-duration resource use, assistive technology, native dialogs, unusual Unicode report content, low storage and forced interruption of installation require further validation.
5. Use a frozen study protocol and independent participant data before making scientific claims. One holdout and synthetic fixtures do not validate personalization.

The supporting files are under E:\reserch project\NeuroAdapt-AI\Test-Reports\Audit. The current test log and SHA-256 list are one directory above it.
