# MODEL EVALUATION GUIDE

Read n before the scores. The last fifth stays out of scaler and classifier fitting. The confusion matrix has actual classes in rows. An off-diagonal entry is a mistake. Balanced accuracy averages class recalls. Weighted F1 favors frequent classes. Export metrics for the full report.

Compare only runs with identical session selection. Feature filtering can change eligibility. One test set cannot support unlimited model selection.

The run identifier hashes ordered selected feature indices, values and mapped labels. Old identifiers used only values and labels. Use the same build for comparisons. The calibrated model fits a separate scaler inside each internal fold. Fold assignment is stratified within the training prefix. The external evaluation still uses the later sessions. In cohort exports training counts personal calibration rows and pooled_training counts the training rows from the other participants.
