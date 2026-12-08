# Model comparison

On 24,137 common chronological test rows with observed occupancy, consumption-only MAE is 1.911 kWh and occupancy-aware MAE is 1.902 kWh. The separate synthetic injection experiment found false-positive rates of 5.76% and 5.47%, respectively, at a fixed 5 kWh excess threshold. These are **synthetic** labels, not real waste incidents. See `models/evaluation/metrics.json` and `research/results/injection.json` for full metrics and reproducibility settings. No real-world waste labels are supplied.

Academic was also held out from training and tested on 3,668 common later rows: MAE was 6.584 kWh for consumption-only and 6.283 kWh for occupancy-aware. See `models/evaluation/heldout_building.json`. This larger cross-building error warns against transferring thresholds without calibration.
