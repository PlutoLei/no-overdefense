# Study facts (source of truth for the manuscript)

- Design: retrospective, single hospital. Chest radiographs from 2019-2023.
- Task: detect pneumothorax. Reference standard: the original radiology report, not re-read.
- Data: 4,180 radiographs from 2,960 patients. Split by patient into development (2,368 patients) and test (592 patients, 836 radiographs, 97 positive).
- Test-set performance of the model: AUC 0.88 (95% CI 0.83 to 0.92). Sensitivity 0.79 (95% CI 0.70 to 0.87) at the threshold chosen on the development set.
- Comparison: logistic regression on radiomic features reached AUC 0.85 on the same test set. Difference 0.03 (95% CI -0.01 to 0.07). The comparison was not pre-specified and the logistic regression was not tuned.
- Not done: no external test (no data from another hospital); calibration was not assessed; no reader study; no prospective evaluation.
