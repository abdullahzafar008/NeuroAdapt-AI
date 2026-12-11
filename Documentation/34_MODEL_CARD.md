# MODEL CARD

Intended use is voluntary reflection and exploratory research. Inputs are guide 15 measures. Labels use a fixed three-category mapping. Model snapshots retain data, seed and library version for refitting. No model ships trained on people. Evaluate coverage across tasks and input devices. Scores are not uniformly calibrated. Retire versions after schema changes.

XGBoost recipes now require matching scikit-learn and XGBoost versions. Older XGBoost runs without version metadata require retraining for explanation. Training a new run or rating a new session leaves existing snapshots intact. Editing historical data clears all versions in that profile.
