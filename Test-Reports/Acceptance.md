Historical record for version 0.1. See [the current audit](../FINAL_AUDIT_REPORT.md).

# Acceptance review • Windows 11 research preview

Checked means only the scope in the evidence column. Partial includes untested or reduced features.

| # | Requested check | State | Evidence or boundary |
|---|---|---|---|
| 1 | Application launches successfully. | Partial | Packaged, offscreen only |
| 2 | No paid API key is required. | Checked | No API or service configuration |
| 3 | No internet is required for normal installed operation. | Partial | Local design and sandbox runs. Clean offline install pending |
| 4 | Local profile creation works. | Checked | Temporary profile creation test |
| 5 | Monitoring requires explicit consent. | Checked | Consent gate and timer-only test |
| 6 | Keyboard statistics work without storing text. | Partial | Simulated transitions only |
| 7 | Mouse statistics work without storing detailed paths. | Partial | Simulated travel and clicks only |
| 8 | Session start, pause, resume and end work. | Checked | Timer-only lifecycle test |
| 9 | Database persistence works. | Checked | Closed and reopened database |
| 10 | Feedback collection works. | Partial | Rating persisted. Free-text UI not exhaustively checked |
| 11 | Personal baseline calculation works. | Checked | Median readback and reset with demo rows |
| 12 | Dataset management works. | Partial | Validation, filtering, exclusion and exports. Limited provenance |
| 13 | Model training works on eligible datasets. | Checked | Six demo algorithms |
| 14 | Insufficient-data handling works. | Checked | Unlabeled and single-class rejection |
| 15 | Evaluation uses genuine metrics. | Checked | Computed confusion totals and reproducibility |
| 16 | Model comparison works. | Checked | Six versions on one future split |
| 17 | Predictions use trained models. | Checked | Recipe refit and inference |
| 18 | Explainability reflects genuine model behavior. | Partial | Median perturbation and permutation scores. No user study |
| 19 | Recommendation controls work. | Partial | Mute and enable controls only |
| 20 | Focus Mode works. | Partial | Simulated interval and automatic pause |
| 21 | Task management works. | Partial | Create and completion tested. No structured scheduling |
| 22 | Analytics use real stored information. | Partial | Stored synthetic records checked. No real observations |
| 23 | Research experiments execute on suitable data. | Partial | Four variants on synthetic fixture participants |
| 24 | Demonstration mode is clearly labeled and isolated. | Checked | Separate database and banner |
| 25 | PDF reports export correctly. | Checked | Four-page demo PDF rendered |
| 26 | CSV export works. | Checked | Demo CSV label verified |
| 27 | Settings persist. | Checked | Dark theme, route and consent readback |
| 28 | Backup and restore work. | Checked | Personal round-trip and rejection of demo backup |
| 29 | Data deletion works. | Partial | Temporary profile deletion. External copies remain |
| 30 | All visible buttons perform their described function. | Partial | Representative controls only |
| 31 | No broken navigation routes. | Checked | All 20 routes at two sizes, offscreen |
| 32 | No fake model performance. | Checked | Metrics calculated from predictions |
| 33 | No fake academic findings. | Checked | Human outcomes pending |
| 34 | No hardcoded user-specific paths. | Checked | Relative runtime paths and Windows environment variables |
| 35 | Production frontend build succeeds. | Checked | Qt bundled in Windows build |
| 36 | Backend automated tests are executed. | Checked | Core tests executed |
| 37 | Frontend automated tests are executed. | Checked | Qt tests executed |
| 38 | Integration tests are executed. | Checked | Lifecycle, research and export checks |
| 39 | Windows packaging is attempted and verified where possible. | Partial | Package smoke test only. No interactive installation |
| 40 | Beginner learning documentation is complete. | Partial | Notes, 15 examples and eight-week outline. Limited depth |
| 41 | Technical documentation matches actual code. | Partial | Reviewed against code. No exhaustive audit |
| 42 | Research documentation is included. | Checked | Proposed protocol and sources |
| 43 | GitHub repository is prepared. | Checked | Local Git only. No publication |
| 44 | Known limitations are documented. | Checked | See KNOWN_LIMITATIONS.md |
| 45 | Final verification report is generated. | Checked | See Test-Reports/Verification.md |
