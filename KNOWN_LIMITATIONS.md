No medical interpretation. Local files are not encrypted. Separate Windows accounts are recommended on shared devices.

## Measurement and consent

Only five session-level inputs are modeled. Keyboard, mouse and foreground transitions are sampled about every 40 ms. The current and previous held-key state and pointer position are transient. Short presses may be missed. No raw key history is stored. The application does not automatically identify password fields. Pause before sensitive activity. The foreground exclusion list takes executable names. Changing sensors requires ending the session. No per-category app history, scrolling, typing intervals, idle inference, multi-window time series or fatigue measurement. Active duration means unpaused elapsed time.

Lock, sleep, Windows permissions, multiple monitors and scaling need live testing. An unavailable foreground or sampling gap over two seconds can pause work. Recovery preserves the latest checkpoint as excluded history. It does not resume tracking. Sensor accuracy has not been tested with real input.

## Research

The fixed label mapping and completeness thresholds are design choices. A single end rating lacks validation as a psychometric scale. One chronological holdout is exploratory. No causal interpretation, inferential statistics, clinical validation, participant outcomes, continuous live scoring or automatic model promotion. Recipes retain private training rows and are refitted for retrospective explanations. Scores below 0.60 trigger a heuristic warning. First model imports and explanations can take time. Dataset hashes represent selected values and labels, not a participant or full study identifier.

The separate pooled analysis relies on honest CSV provenance, distinct people and consent confirmed by the operator. It lacks a built-in participant registry, questionnaire suite, dedicated controlled tasks, automatic withdrawal processing or audit-grade provenance. No real participant file was used. No formal cross-validation dashboard, learning curves, SHAP plots or custom hyperparameter editor. Session edits invalidate saved runs. Backups and external exports require separate deletion.

## Product scope

Recommendations are simple duration and task rules with a mute setting. Focus pauses at the interval and suggests a break. No automatic restart, operating-system notification control, adaptive scheduling, tray agent or quiet hours. Tasks support a free-text title and completion. Task linkage and most optional feedback are manual notes. No structured deadlines or automatic time accounting. Some routes share the same controls. Charts show recent sessions and rating counts. Reporting is a combined session and evaluation report, with limited Unicode handling. No automatic retention policy, encryption or server sync. SQLite schema v1 has no upgrade path from later schemas.

## Deployment

Unsigned x64 preview. Windows 11 offscreen checks do not verify an interactive install or Windows 10. Installation adds registry information and shortcuts only when actually run. Uninstall may leave empty directories and its own file. Portable mode extracts runtime files on each launch and keeps profiles in LocalAppData. With exceptionally long TEMP paths the launcher may need write access beside the executable. Do not run on read-only media in that situation. Check licenses before redistribution. The presentation is local editable HTML. The guides are concise study notes, not a full textbook or exhaustive code commentary.
