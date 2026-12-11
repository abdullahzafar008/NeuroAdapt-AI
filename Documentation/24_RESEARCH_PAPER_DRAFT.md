# Privacy-Preserving Personalized Cognitive Workload Estimation Using Keyboard and Mouse Interaction Dynamics

Proposed study protocol · no participant results

## Abstract
Can personal history improve prediction of a person's own reported workload on later tasks? We propose comparing four logistic classifiers using the same future sessions for each participant. Local aggregation removes text from the feature space. Residual behavioral patterns can still identify individuals. The software demonstration uses artificial records only.

Keywords include human-computer interaction, self-report, workload, personalization and temporal validation.

## Introduction and motivation
Two people may type at different speeds during equally demanding work. A single decision rule may therefore confuse style with perceived demand. The study asks whether deviations, personal fitting or explicitly recording task type address that problem.

## Related work
Hart and Staveland [1] describe a multidimensional workload instrument. The present single question reduces reporting burden but loses construct detail. Vizer, Zhou and Sears [2] studied stress using typing and linguistic information. Their target and feature access differ from ours. Neither paper establishes performance for this application.

## Questions and hypotheses
Primary hypothesis H1 predicts greater participant-level macro F1 for D than A. Secondary hypotheses predict B above A and C above D. Report negative differences as well as positive ones. Treat repeated feature searches as exploratory.

## Architecture and collection protocol
After institutional review and written informed consent, assign aliases and separate Windows accounts. Counterbalance reading, arithmetic and editing blocks across visits. Record device changes separately. Let participants skip or withdraw. Collect one rating after each block. Avoid instrumenting private correspondence. Record missed blocks and reasons without guessing labels.

## Features and design
Keyboard and pointer state are sampled into counters. SQLite stores five aggregates per session. Include sessions lasting at least 60 seconds with all five inputs and a rating. Collapse 1–2, 3 and 4–5 to three classes. Split each history at floor(0.8 n) in creation order. Require four training observations per class and one per class in testing. This criterion can select atypically balanced participants. Report exclusions.

## Models and evaluation
A trains on the early portions of all other participants. B adds deviations from each person's early median and requires target calibration. C trains personally with activity indicators learned from early rows. D trains personally on raw measures. Each scaler fits its training partition only. Use the same later rows within person. A is the only cold-start comparison.

## Results pending
Research Lab exports one JSON record per eligible participant with training size, test size and four macro F1 scores. No inferential results are available. Before enrollment, plan sample size around a meaningful paired difference and estimate uncertainty by resampling participants, never individual keystrokes.

## Discussion, ethics and future work
Temporal drift, reading inactivity, missing labels, convenience sampling and inconsistent hardware may change estimates. Restrict access, agree a retention period, protect exported copies and honor withdrawal. No employment or clinical decisions. Validate the short item against a separate established questionnaire and repeat on unseen devices.

## References
[1] Sandra G. Hart and Lowell E. Staveland (1988). Development of NASA-TLX (Task Load Index): Results of Empirical and Theoretical Research. Advances in Psychology 52, 139–183. https://doi.org/10.1016/S0166-4115(08)62386-9

[2] Lisa M. Vizer, Lina Zhou and Andrew Sears (2009). Automated stress detection using keystroke and linguistic features: An exploratory study. International Journal of Human-Computer Studies. https://doi.org/10.1016/j.ijhcs.2009.07.005
