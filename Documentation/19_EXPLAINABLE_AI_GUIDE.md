# EXPLAINABLE AI GUIDE

Permutation importance is the average drop in held-out macro F1 after shuffling one column three times. A negative number means shuffling improved this sample. Correlated measures can mask each other.

Local explanation subtracts the winning-class score after replacing one value with its training median from the original score. Contributions need not sum to the prediction. The 0.60 warning is a heuristic.
