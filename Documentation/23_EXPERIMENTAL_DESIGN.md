# EXPERIMENTAL DESIGN

## Hypotheses
Primary hypothesis H1 predicts greater participant-level macro F1 for D than A. Secondary hypotheses predict B above A and C above D. Report negative differences as well as positive ones. Treat repeated feature searches as exploratory.

## Architecture and collection protocol
After institutional review and written informed consent, assign aliases and separate Windows accounts. Counterbalance reading, arithmetic and editing blocks across visits. Record device changes separately. Let participants skip or withdraw. Collect one rating after each block. Avoid instrumenting private correspondence. Record missed blocks and reasons without guessing labels.

## Features and design
Keyboard and pointer state are sampled into counters. SQLite stores five aggregates per session. Include sessions lasting at least 60 seconds with all five inputs and a rating. Collapse 1–2, 3 and 4–5 to three classes. Split each history at floor(0.8 n) in creation order. Require four training observations per class and one per class in testing. This criterion can select atypically balanced participants. Report exclusions.

## Models and evaluation
A trains on the early portions of all other participants. B adds deviations from each person's early median and requires target calibration. C trains personally with activity indicators learned from early rows. D trains personally on raw measures. Each scaler fits its training partition only. Use the same later rows within person. A is the only cold-start comparison.

## Results pending
Research Lab exports one JSON record per eligible participant with training size, test size and four macro F1 scores. No inferential results are available. Before enrollment, plan sample size around a meaningful paired difference and estimate uncertainty by resampling participants, never individual keystrokes.
